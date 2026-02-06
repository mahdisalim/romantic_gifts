# Romantic Gifts - هدیه‌های عاشقانه

A full-featured romantic gifting & surprise service e-commerce platform built with Django for the Iranian market.

## 🎯 Features

### 🧠 UX & Psychology Layer
- **Emotion-driven UI**: Designed with romantic psychology principles
- **Premium romantic tone**: Colors include rose, red, champagne gold, soft purple, cream
- **Emotional microcopy**: "Create her perfect moment", "A gift she'll never forget"
- **Scenario-based landing sections**: Tailored content per occasion

### 📅 Occasion Engine
- **Dynamic Occasion System**: Birthday, Anniversary, Valentine's Day, Women's Day, Mother's Day, Sepandarmadgan, Just Because
- **Theme Integration**: Each occasion has its own theme, color palette, and banner
- **Admin Management**: Easy occasion creation and management via Django admin
- **Gift Filters**: Occasion-specific product filtering

### 🎨 Theme Manager
- **Dynamic Theme Switching**: Multiple themes (Valentine, Birthday, Luxury, Minimal, Fantasy, Seasonal)
- **Auto-Apply**: Themes automatically apply based on selected occasion
- **Customizable**: Colors, fonts, animations, and layout styles
- **User Preferences**: Users can save their favorite themes

### 🎁 Smart Gift Recommendation
- **Interactive Quiz**: Asks users about occasion, budget, partner details, personality
- **AI-Powered Scoring**: Intelligent product filtering and recommendation
- **Personalized Results**: Tailored gift suggestions based on user responses

### 🛍 E-Commerce Core
- **Product Catalog**: Full product management with variants and images
- **Shopping Cart**: Session-based and user cart management
- **Checkout Process**: Complete checkout with address management
- **Iran Payment Gateway**: Zarinpal integration (sandbox mode available)
- **Order Management**: Full order tracking and status management
- **Gift Options**: Gift wrapping, message cards, scheduled delivery
- **Anonymous Surprise**: Option for anonymous gift sending

### 🧑‍💼 Admin Dashboard
- **Comprehensive Management**: Products, occasions, themes, orders, users
- **Content Management**: Banners, emotional copy, testimonials
- **Analytics**: Order tracking and user behavior insights

## 🚀 Quick Start

### One-Command Setup (Recommended)

**Windows:**
```bash
setup.bat
```

**Linux/Mac:**
```bash
chmod +x setup.sh
./setup.sh
```

This script will:
- Create and activate virtual environment
- Install all dependencies
- Run database migrations
- Load demo data
- Create admin user (admin/admin123)
- Collect static files

### Manual Setup

1. **Clone and navigate**
```bash
cd romantic_gifts
```

2. **Create virtual environment**
```bash
python -m venv venv
# Windows: venv\Scripts\activate
# Linux/Mac: source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Environment setup**
```bash
cp .env.example .env
# Edit .env with your settings
```

5. **Database setup**
```bash
python manage.py makemigrations
python manage.py migrate
```

6. **Load demo data**
```bash
python manage.py create_demo_data
```

7. **Start server**
```bash
python manage.py runserver 0.0.0.0:8000
```

## 🌐 Access Points

- **Main Website**: http://localhost:8000
- **Admin Panel**: http://localhost:8000/admin
- **Admin Login**: admin / admin123

## 📁 Project Structure

```
romantic_gifts/
├── romantic_gifts/          # Main Django project
│   ├── settings.py         # Django settings
│   ├── urls.py            # Main URL configuration
│   └── wsgi.py            # WSGI configuration
├── core/                   # Core app (home, contact, etc.)
├── occasions/              # Occasion management
├── themes/                 # Theme management system
├── products/               # Product catalog
├── recommendations/         # Gift recommendation engine
├── cart/                   # Shopping cart functionality
├── orders/                 # Order management
├── users/                  # User management and profiles
├── payments/               # Payment processing
├── templates/              # HTML templates
├── static/                 # Static files (CSS, JS, images)
├── media/                  # User uploaded files
├── management/             # Django management commands
├── requirements.txt        # Python dependencies
├── setup.sh               # Linux/Mac setup script
├── setup.bat              # Windows setup script
└── README.md              # This file
```

## 🎨 Demo Data

The setup script creates realistic demo data including:

- **2 Themes**: Romantic Rose, Valentine Red
- **3 Occasions**: Valentine's Day, Anniversary, Birthday
- **4 Categories**: Flowers & Plants, Jewelry, Chocolate & Sweets, Perfume & Beauty
- **4 Products**: Romantic gifts with pricing and inventory
- **Banners**: Promotional banners
- **Testimonials**: Customer reviews
- **Admin User**: admin / admin123

## 🎯 Key Features Demo

### Theme System
- Navigate to `/themes/` to see available themes
- Themes auto-switch based on selected occasions
- CSS variables control colors, fonts, and layouts

### Recommendation Engine
- Visit `/recommendations/` to take the gift quiz
- System suggests gifts based on:
  - Occasion type
  - Budget range
  - Partner personality
  - Relationship type

### Shopping Experience
- Browse products with romantic descriptions
- Add gift wrapping and message cards
- Anonymous gift sending option
- Persian RTL support

## � Configuration

### Environment Variables
Edit `.env` file:
```bash
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database (SQLite for development)
# DATABASE_URL=sqlite:///db.sqlite3

# Email (console for development)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend

# Payment (sandbox mode)
ZARINPAL_MERCHANT_ID=your-merchant-id
ZARINPAL_SANDBOX=True
```

### Payment Gateway Setup
1. Get Zarinpal merchant ID
2. Add to `.env` file
3. Set `ZARINPAL_SANDBOX=False` for production

## 📱 Features

### Multilingual Support
- **Persian (Farsi)**: Primary language, RTL layout
- **English**: Secondary language, LTR layout
- **Language Switcher**: In header navigation

### Mobile Responsive
- **Mobile-first**: Optimized for all devices
- **Touch-friendly**: Large buttons and gestures
- **Progressive Web App**: Ready for mobile deployment

### Security Features
- **CSRF Protection**: Enabled by default
- **Secure Headers**: Production-ready security
- **User Authentication**: Email-based login system
- **Data Validation**: Comprehensive form validation

## � Development

### Running Tests
```bash
python manage.py test
```

### Code Quality
```bash
# Format code
black .
isort .

# Check quality
flake8 .
```

### Creating New Themes
1. Go to Django Admin → Themes
2. Create new theme with custom colors
3. Upload theme assets
4. Set as default or associate with occasions

### Adding New Occasions
1. Django Admin → Occasions
2. Create occasion with emotional copy
3. Upload banner images
4. Set color scheme and theme

## 🚀 Production Deployment

### Environment Setup
1. Set `DEBUG=False` in `.env`
2. Configure PostgreSQL database
3. Set up Redis for Celery
4. Configure static file serving
5. Set up payment gateways

### Deployment Commands
```bash
# Collect static files
python manage.py collectstatic --noinput

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser
```

### Docker Deployment
```bash
# Build image
docker build -t romantic-gifts .

# Run container
docker run -p 8000:8000 romantic-gifts
```

## 🆘 Troubleshooting

### Common Issues

**Migration Errors:**
```bash
python manage.py makemigrations
python manage.py migrate --fake-initial
```

**Static Files Not Loading:**
```bash
python manage.py collectstatic --noinput --clear
```

**Admin Panel Not Accessible:**
```bash
python manage.py createsuperuser
# Use admin/admin123 from demo data
```

**Theme Not Applying:**
- Check theme is active in admin
- Verify middleware order in settings.py
- Clear browser cache

### Getting Help

1. Check Django admin at `/admin`
2. Review error logs in console
3. Verify `.env` configuration
4. Ensure all dependencies installed

## 📄 License

This project is licensed under the MIT License.

## 🎯 Future Enhancements

- [ ] Mobile app (React Native)
- [ ] Advanced AI recommendations
- [ ] Multi-vendor marketplace
- [ ] Subscription boxes
- [ ] Video messages
- [ ] AR gift preview

---

**Built with ❤️ for creating perfect romantic moments**

### Quick Commands Reference

```bash
# Start development server
python manage.py runserver 0.0.0.0:8000

# Create superuser
python manage.py createsuperuser

# Load demo data
python manage.py create_demo_data

# Collect static files
python manage.py collectstatic

# Run migrations
python manage.py makemigrations && python manage.py migrate
```

### Admin Login Info
- **Username**: admin
- **Password**: admin123
- **URL**: http://localhost:8000/admin
