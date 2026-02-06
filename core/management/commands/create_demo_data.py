from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from themes.models import Theme
from occasions.models import Occasion
from products.models import Category, Product
from core.models import Banner, EmotionalCopy, Testimonial
from decimal import Decimal

User = get_user_model()

class Command(BaseCommand):
    help = 'Create demo data for the Romantic Gifts platform'

    def handle(self, *args, **options):
        self.stdout.write('🌹 Creating demo data for Romantic Gifts...')
        
        # Create themes
        self.create_themes()
        
        # Create occasions
        self.create_occasions()
        
        # Create categories
        self.create_categories()
        
        # Create products
        self.create_products()
        
        # Create banners
        self.create_banners()
        
        # Create emotional copy
        self.create_emotional_copy()
        
        # Create testimonials
        self.create_testimonials()
        
        # Create admin user
        self.create_admin_user()
        
        self.stdout.write(self.style.SUCCESS('✅ Demo data created successfully!'))

    def create_themes(self):
        self.stdout.write('Creating themes...')
        
        themes_data = [
            {
                'name': 'Romantic Rose',
                'slug': 'romantic-rose',
                'primary_color': '#E91E63',
                'secondary_color': '#F8BBD0',
                'accent_color': '#FF4081',
                'is_default': True,
                'order': 1,
            },
            {
                'name': 'Valentine Red',
                'slug': 'valentine-red',
                'primary_color': '#FF1744',
                'secondary_color': '#FFCDD2',
                'accent_color': '#F50057',
                'is_default': False,
                'order': 2,
            },
        ]
        
        for theme_data in themes_data:
            theme, created = Theme.objects.get_or_create(
                slug=theme_data['slug'],
                defaults=theme_data
            )
            if created:
                self.stdout.write(f'  ✅ Created theme: {theme.name}')

    def create_occasions(self):
        self.stdout.write('Creating occasions...')
        
        occasions_data = [
            {
                'name': 'Valentine\'s Day',
                'slug': 'valentines-day',
                'emotional_headline': 'Love is in the Air',
                'emotional_subtext': 'Make this Valentine\'s unforgettable',
                'call_to_action': 'Shop Valentine Gifts',
                'is_featured': True,
                'order': 1,
            },
            {
                'name': 'Anniversary',
                'slug': 'anniversary',
                'emotional_headline': 'Celebrating Your Love Story',
                'emotional_subtext': 'Another year of beautiful memories',
                'call_to_action': 'Find Anniversary Gifts',
                'is_featured': True,
                'order': 2,
            },
            {
                'name': 'Birthday',
                'slug': 'birthday',
                'emotional_headline': 'Make Their Day Special',
                'emotional_subtext': 'Birthday wishes come true',
                'call_to_action': 'Shop Birthday Gifts',
                'is_featured': False,
                'order': 3,
            },
        ]
        
        for occasion_data in occasions_data:
            occasion, created = Occasion.objects.get_or_create(
                slug=occasion_data['slug'],
                defaults=occasion_data
            )
            if created:
                self.stdout.write(f'  ✅ Created occasion: {occasion.name}')

    def create_categories(self):
        self.stdout.write('Creating categories...')
        
        categories_data = [
            {
                'name': 'Flowers & Plants',
                'slug': 'flowers-plants',
                'color': '#E91E63',
                'icon': 'bi-flower1',
                'order': 1,
            },
            {
                'name': 'Jewelry',
                'slug': 'jewelry',
                'color': '#FFD700',
                'icon': 'bi-gem',
                'order': 2,
            },
            {
                'name': 'Chocolate & Sweets',
                'slug': 'chocolate-sweets',
                'color': '#8B4513',
                'icon': 'bi-cake2',
                'order': 3,
            },
            {
                'name': 'Perfume & Beauty',
                'slug': 'perfume-beauty',
                'color': '#FF69B4',
                'icon': 'bi-droplet',
                'order': 4,
            },
        ]
        
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                slug=cat_data['slug'],
                defaults=cat_data
            )
            if created:
                self.stdout.write(f'  ✅ Created category: {category.name}')

    def create_products(self):
        self.stdout.write('Creating products...')
        
        products_data = [
            {
                'name': 'Romantic Rose Bouquet',
                'slug': 'romantic-rose-bouquet',
                'sku': 'RG001',
                'price': Decimal('299000'),
                'compare_price': Decimal('399000'),
                'stock_quantity': 50,
                'short_description': 'Beautiful red roses arranged with love',
                'emotional_tagline': 'Classic symbol of eternal love',
                'is_featured': True,
                'relationship_types': ['married', 'dating', 'engaged'],
                'personality_styles': ['romantic', 'traditional', 'elegant'],
                'vendor': 'Romantic Flowers Co.',
            },
            {
                'name': 'Heart Necklace Silver',
                'slug': 'heart-necklace-silver',
                'sku': 'RG002',
                'price': Decimal('189000'),
                'stock_quantity': 30,
                'short_description': 'Elegant silver heart pendant necklace',
                'emotional_tagline': 'Wear my heart on your neck',
                'is_featured': True,
                'relationship_types': ['dating', 'married', 'engaged'],
                'personality_styles': ['modern', 'elegant', 'casual'],
                'vendor': 'Silver Jewelry Ltd.',
            },
            {
                'name': 'Luxury Chocolate Box',
                'slug': 'luxury-chocolate-box',
                'sku': 'RG003',
                'price': Decimal('450000'),
                'compare_price': Decimal('599000'),
                'stock_quantity': 15,
                'short_description': 'Premium imported chocolates in elegant packaging',
                'emotional_tagline': 'Sweet moments of indulgence',
                'is_featured': True,
                'relationship_types': ['married', 'dating', 'engaged'],
                'personality_styles': ['luxury', 'sophisticated', 'romantic'],
                'vendor': 'ChocoLux International',
            },
            {
                'name': 'Romantic Perfume Set',
                'slug': 'romantic-perfume-set',
                'sku': 'RG004',
                'price': Decimal('650000'),
                'stock_quantity': 20,
                'short_description': 'Exclusive fragrance collection for her',
                'emotional_tagline': 'Scent of love and desire',
                'is_featured': True,
                'relationship_types': ['married', 'engaged'],
                'personality_styles': ['luxury', 'elegant', 'sophisticated'],
                'vendor': 'Fragrance House',
            },
        ]
        
        for prod_data in products_data:
            product, created = Product.objects.get_or_create(
                sku=prod_data['sku'],
                defaults=prod_data
            )
            if created:
                self.stdout.write(f'  ✅ Created product: {product.name}')

    def create_banners(self):
        self.stdout.write('Creating banners...')
        
        banners_data = [
            {
                'title': 'Valentine\'s Special',
                'subtitle': '20% off on all romantic gifts',
                'link': '/products/',
                'order': 1,
            },
            {
                'title': 'New Arrivals',
                'subtitle': 'Fresh collection of romantic gifts',
                'link': '/products/',
                'order': 2,
            },
        ]
        
        for banner_data in banners_data:
            banner, created = Banner.objects.get_or_create(
                title=banner_data['title'],
                defaults=banner_data
            )
            if created:
                self.stdout.write(f'  ✅ Created banner: {banner.title}')

    def create_emotional_copy(self):
        self.stdout.write('Creating emotional copy...')
        
        copy_data = [
            {
                'headline': 'Create Her Perfect Moment',
                'subheadline': 'Every gift tells a story of love',
                'section': 'hero',
                'page': 'home',
            },
            {
                'headline': 'Gifts That Speak From The Heart',
                'subheadline': 'Thoughtfully selected for your special someone',
                'section': 'featured',
                'page': 'home',
            },
        ]
        
        for copy_item in copy_data:
            copy, created = EmotionalCopy.objects.get_or_create(
                section=copy_item['section'],
                page=copy_item['page'],
                defaults=copy_item
            )
            if created:
                self.stdout.write(f'  ✅ Created emotional copy: {copy.headline}')

    def create_testimonials(self):
        self.stdout.write('Creating testimonials...')
        
        testimonials_data = [
            {
                'author_name': 'Happy Husband',
                'author_title': 'Verified Buyer',
                'content': 'Amazing service! My wife loved the anniversary gift I got here.',
                'rating': 5,
                'is_featured': True,
            },
            {
                'author_name': 'Satisfied Girlfriend',
                'author_title': 'Repeat Customer',
                'content': 'The gift recommendations were perfect! Found exactly what I was looking for.',
                'rating': 5,
                'is_featured': True,
            },
            {
                'author_name': 'Loving Boyfriend',
                'author_title': 'First Time Buyer',
                'content': 'Beautiful packaging and fast delivery. Made my girlfriend\'s birthday special!',
                'rating': 5,
                'is_featured': False,
            },
        ]
        
        for testimonial_data in testimonials_data:
            testimonial, created = Testimonial.objects.get_or_create(
                author_name=testimonial_data['author_name'],
                content=testimonial_data['content'],
                defaults=testimonial_data
            )
            if created:
                self.stdout.write(f'  ✅ Created testimonial: {testimonial.author_name}')

    def create_admin_user(self):
        self.stdout.write('Creating admin user...')
        
        if not User.objects.filter(username='admin').exists():
            admin_user = User.objects.create_superuser(
                username='admin',
                email='admin@romanticgifts.com',
                password='admin123',
                first_name='Admin',
                last_name='User'
            )
            self.stdout.write(f'  ✅ Created admin user: {admin_user.username}')
            self.stdout.write(f'  📝 Login: admin / admin123')
        else:
            self.stdout.write('  ⚠️ Admin user already exists')
