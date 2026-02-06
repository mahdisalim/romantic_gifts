import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _
from parler.models import TranslatableModel, TranslatedFields
from django.contrib.auth import get_user_model
from core.models import TimeStampedModel
from decimal import Decimal

User = get_user_model()


class PaymentGateway(TimeStampedModel, TranslatableModel):
    translations = TranslatedFields(
        name=models.CharField(max_length=100, verbose_name=_('Name')),
        description=models.TextField(blank=True, verbose_name=_('Description')),
    )
    
    gateway_code = models.CharField(max_length=50, unique=True, verbose_name=_('Gateway Code'))
    is_active = models.BooleanField(default=True, verbose_name=_('Is Active'))
    is_sandbox = models.BooleanField(default=False, verbose_name=_('Is Sandbox'))
    
    # Gateway configuration (encrypted in production)
    merchant_id = models.CharField(max_length=200, blank=True, verbose_name=_('Merchant ID'))
    api_key = models.CharField(max_length=500, blank=True, verbose_name=_('API Key'))
    secret_key = models.CharField(max_length=500, blank=True, verbose_name=_('Secret Key'))
    
    # Supported features
    supports_refund = models.BooleanField(default=True, verbose_name=_('Supports Refund'))
    supports_partial_refund = models.BooleanField(default=True, verbose_name=_('Supports Partial Refund'))
    
    # Fees
    fixed_fee = models.DecimalField(max_digits=10, decimal_places=0, default=0, verbose_name=_('Fixed Fee'))
    percentage_fee = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name=_('Percentage Fee'))
    
    order = models.PositiveIntegerField(default=0, verbose_name=_('Order'))
    
    class Meta:
        verbose_name = _('Payment Gateway')
        verbose_name_plural = _('Payment Gateways')
        ordering = ['order', 'name']

    def __str__(self):
        return self.name


class Payment(TimeStampedModel):
    PAYMENT_STATUS_CHOICES = [
        ('pending', _('Pending')),
        ('processing', _('Processing')),
        ('completed', _('Completed')),
        ('failed', _('Failed')),
        ('cancelled', _('Cancelled')),
        ('refunded', _('Refunded')),
        ('partially_refunded', _('Partially Refunded')),
    ]
    
    PAYMENT_TYPE_CHOICES = [
        ('order', _('Order Payment')),
        ('wallet_topup', _('Wallet Top-up')),
        ('refund', _('Refund')),
    ]
    
    # Payment identification
    payment_id = models.CharField(max_length=100, unique=True, verbose_name=_('Payment ID'))
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_('User'))
    order = models.ForeignKey('orders.Order', on_delete=models.CASCADE, null=True, blank=True, verbose_name=_('Order'))
    
    # Payment details
    gateway = models.ForeignKey(PaymentGateway, on_delete=models.PROTECT, verbose_name=_('Gateway'))
    payment_type = models.CharField(max_length=20, choices=PAYMENT_TYPE_CHOICES, default='order', verbose_name=_('Payment Type'))
    status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending', verbose_name=_('Status'))
    
    # Amounts
    amount = models.DecimalField(max_digits=12, decimal_places=0, verbose_name=_('Amount'))
    currency = models.CharField(max_length=3, default='IRR', verbose_name=_('Currency'))
    
    # Gateway references
    gateway_transaction_id = models.CharField(max_length=200, blank=True, verbose_name=_('Gateway Transaction ID'))
    gateway_reference = models.CharField(max_length=200, blank=True, verbose_name=_('Gateway Reference'))
    
    # Fees
    gateway_fee = models.DecimalField(max_digits=10, decimal_places=0, default=0, verbose_name=_('Gateway Fee'))
    
    # Callback and return URLs
    callback_url = models.URLField(blank=True, verbose_name=_('Callback URL'))
    return_url = models.URLField(blank=True, verbose_name=_('Return URL'))
    
    # Metadata
    metadata = models.JSONField(default=dict, blank=True, verbose_name=_('Metadata'))
    
    class Meta:
        verbose_name = _('Payment')
        verbose_name_plural = _('Payments')
        ordering = ['-created_at']

    def __str__(self):
        return f"Payment {self.payment_id}"

    def save(self, *args, **kwargs):
        if not self.payment_id:
            self.payment_id = self.generate_payment_id()
        super().save(*args, **kwargs)

    def generate_payment_id(self):
        import datetime
        timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
        random_suffix = str(uuid.uuid4())[:8].upper()
        return f"PAY{timestamp}{random_suffix}"

    def get_amount_display(self):
        return f"{self.amount:,.0f} تومان"

    def is_successful(self):
        return self.status == 'completed'

    def can_be_refunded(self):
        return self.status == 'completed' and self.gateway.supports_refund


class PaymentRefund(TimeStampedModel):
    REFUND_STATUS_CHOICES = [
        ('pending', _('Pending')),
        ('processing', _('Processing')),
        ('completed', _('Completed')),
        ('failed', _('Failed')),
    ]
    
    # Refund identification
    refund_id = models.CharField(max_length=100, unique=True, verbose_name=_('Refund ID'))
    payment = models.ForeignKey(Payment, on_delete=models.CASCADE, related_name='refunds', verbose_name=_('Payment'))
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_('User'))
    
    # Refund details
    status = models.CharField(max_length=20, choices=REFUND_STATUS_CHOICES, default='pending', verbose_name=_('Status'))
    amount = models.DecimalField(max_digits=12, decimal_places=0, verbose_name=_('Amount'))
    currency = models.CharField(max_length=3, default='IRR', verbose_name=_('Currency'))
    
    # Gateway references
    gateway_refund_id = models.CharField(max_length=200, blank=True, verbose_name=_('Gateway Refund ID'))
    gateway_reference = models.CharField(max_length=200, blank=True, verbose_name=_('Gateway Reference'))
    
    # Reason
    reason = models.TextField(verbose_name=_('Reason'))
    admin_notes = models.TextField(blank=True, verbose_name=_('Admin Notes'))
    
    class Meta:
        verbose_name = _('Payment Refund')
        verbose_name_plural = _('Payment Refunds')
        ordering = ['-created_at']

    def __str__(self):
        return f"Refund {self.refund_id}"

    def save(self, *args, **kwargs):
        if not self.refund_id:
            self.refund_id = self.generate_refund_id()
        super().save(*args, **kwargs)

    def generate_refund_id(self):
        import datetime
        timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
        random_suffix = str(uuid.uuid4())[:8].upper()
        return f"REF{timestamp}{random_suffix}"


class Wallet(TimeStampedModel):
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name=_('User'))
    balance = models.DecimalField(max_digits=12, decimal_places=0, default=0, verbose_name=_('Balance'))
    currency = models.CharField(max_length=3, default='IRR', verbose_name=_('Currency'))
    
    # Limits
    daily_limit = models.DecimalField(max_digits=12, decimal_places=0, null=True, blank=True, verbose_name=_('Daily Limit'))
    monthly_limit = models.DecimalField(max_digits=12, decimal_places=0, null=True, blank=True, verbose_name=_('Monthly Limit'))
    
    is_active = models.BooleanField(default=True, verbose_name=_('Is Active'))
    
    class Meta:
        verbose_name = _('Wallet')
        verbose_name_plural = _('Wallets')

    def __str__(self):
        return f"{self.user.email}'s Wallet"

    def get_balance_display(self):
        return f"{self.balance:,.0f} تومان"

    def can_withdraw(self, amount):
        return self.balance >= amount and self.is_active


class WalletTransaction(TimeStampedModel):
    TRANSACTION_TYPE_CHOICES = [
        ('credit', _('Credit')),
        ('debit', _('Debit')),
    ]
    
    TRANSACTION_STATUS_CHOICES = [
        ('pending', _('Pending')),
        ('completed', _('Completed')),
        ('failed', _('Failed')),
    ]
    
    wallet = models.ForeignKey(Wallet, on_delete=models.CASCADE, related_name='transactions', verbose_name=_('Wallet'))
    transaction_id = models.CharField(max_length=100, unique=True, verbose_name=_('Transaction ID'))
    
    # Transaction details
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPE_CHOICES, verbose_name=_('Transaction Type'))
    status = models.CharField(max_length=20, choices=TRANSACTION_STATUS_CHOICES, default='pending', verbose_name=_('Status'))
    
    # Amounts
    amount = models.DecimalField(max_digits=12, decimal_places=0, verbose_name=_('Amount'))
    balance_before = models.DecimalField(max_digits=12, decimal_places=0, verbose_name=_('Balance Before'))
    balance_after = models.DecimalField(max_digits=12, decimal_places=0, verbose_name=_('Balance After'))
    
    # References
    reference_type = models.CharField(
        max_length=50,
        choices=[
            ('payment', _('Payment')),
            ('refund', _('Refund')),
            ('topup', _('Top-up')),
            ('bonus', _('Bonus')),
            ('adjustment', _('Adjustment')),
        ],
        verbose_name=_('Reference Type')
    )
    reference_id = models.CharField(max_length=100, blank=True, verbose_name=_('Reference ID'))
    
    # Description
    description = models.TextField(verbose_name=_('Description'))
    admin_notes = models.TextField(blank=True, verbose_name=_('Admin Notes'))
    
    class Meta:
        verbose_name = _('Wallet Transaction')
        verbose_name_plural = _('Wallet Transactions')
        ordering = ['-created_at']

    def __str__(self):
        return f"Transaction {self.transaction_id}"

    def save(self, *args, **kwargs):
        if not self.transaction_id:
            self.transaction_id = self.generate_transaction_id()
        super().save(*args, **kwargs)

    def generate_transaction_id(self):
        import datetime
        timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
        random_suffix = str(uuid.uuid4())[:8].upper()
        return f"WAL{timestamp}{random_suffix}"


class PaymentMethod(TimeStampedModel):
    METHOD_TYPE_CHOICES = [
        ('credit_card', _('Credit Card')),
        ('debit_card', _('Debit Card')),
        ('bank_transfer', _('Bank Transfer')),
        ('wallet', _('Wallet')),
        ('cash_on_delivery', _('Cash on Delivery')),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name=_('User'))
    method_type = models.CharField(max_length=20, choices=METHOD_TYPE_CHOICES, verbose_name=_('Method Type'))
    
    # Method details (encrypted in production)
    card_last_four = models.CharField(max_length=4, blank=True, verbose_name=_('Card Last Four'))
    card_brand = models.CharField(max_length=50, blank=True, verbose_name=_('Card Brand'))
    expiry_month = models.CharField(max_length=2, blank=True, verbose_name=_('Expiry Month'))
    expiry_year = models.CharField(max_length=4, blank=True, verbose_name=_('Expiry Year'))
    
    # Bank transfer details
    bank_name = models.CharField(max_length=100, blank=True, verbose_name=_('Bank Name'))
    account_number = models.CharField(max_length=50, blank=True, verbose_name=_('Account Number'))
    
    # Gateway token
    gateway_token = models.CharField(max_length=200, blank=True, verbose_name=_('Gateway Token'))
    
    is_default = models.BooleanField(default=False, verbose_name=_('Is Default'))
    is_active = models.BooleanField(default=True, verbose_name=_('Is Active'))
    
    class Meta:
        verbose_name = _('Payment Method')
        verbose_name_plural = _('Payment Methods')
        ordering = ['-is_default', '-created_at']

    def __str__(self):
        if self.method_type in ['credit_card', 'debit_card']:
            return f"{self.get_method_type_display()} ****{self.card_last_four}"
        return self.get_method_type_display()

    def save(self, *args, **kwargs):
        if self.is_default:
            PaymentMethod.objects.filter(user=self.user, is_default=True).exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)
