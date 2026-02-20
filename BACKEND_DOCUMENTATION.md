# Zey Shop Backend Documentation

## Table of Contents
1. [Project Overview](#project-overview)
2. [Architecture](#architecture)
3. [Models](#models)
4. [API Endpoints](#api-endpoints)
5. [Security Considerations](#security-considerations)
6. [Performance Optimizations](#performance-optimizations)
7. [Code Quality & Improvements](#code-quality--improvements)

---

## Project Overview

**Zey Shop** is a Django-based e-commerce web application implementing the MVT (Model-View-Template) pattern. The project provides a complete online shopping experience with product browsing, user authentication, shopping cart, reviews, and order management.

### Tech Stack
- **Framework**: Django 5.x
- **Database**: SQLite (development) / PostgreSQL (production-ready)
- **Template Engine**: Django Templates
- **Authentication**: Django Session-based Auth
- **Frontend**: Bootstrap 5 + Custom CSS

### Project Structure
```
zey shop/
├── apps/
│   ├── core/          # Home, About, Contact pages
│   ├── products/      # Product catalog, cart, reviews
│   └── users/        # User authentication & profiles
├── config/           # Django settings
├── templates/        # HTML templates
└── static/           # CSS, JS, images
```

---

## Architecture

### MVT Pattern Implementation

This project follows Django's **Model-View-Template** pattern:

```
┌─────────────────────────────────────────────────────────────┐
│                        TEMPLATES                             │
│  (HTML + CSS - presentation layer)                          │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                         VIEWS                                │
│  (Business logic - request/response handling)               │
│  - Function-based views                                     │
│  - Class-based views (ListView, DetailView, TemplateView)  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                        MODELS                                │
│  (Data layer - database schema)                             │
│  - User (custom AbstractUser)                               │
│  - Product, Category, ProductImage                          │
│  - Review, Order, OrderItem                                 │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                       DATABASE                               │
│  (SQLite/PostgreSQL)                                        │
└─────────────────────────────────────────────────────────────┘
```

### App Responsibilities

| App | Purpose |
|-----|---------|
| `core` | Static pages (home, about, contact) |
| `products` | Product catalog, cart, reviews, orders |
| `users` | Authentication, user profiles |

---

## Models

### User Model (`users.User`)

Extends Django's `AbstractUser` with e-commerce fields:

| Field | Type | Description |
|-------|------|-------------|
| `phone` | CharField(max=20) | Contact phone number |
| `address` | CharField(max=250) | Shipping address |
| `city` | CharField(max=100) | City |
| `country` | CharField(max=100) | Country |
| `postal_code` | CharField(max=20) | Zip/postal code |
| `avatar` | ImageField | Profile picture |
| `created_at` | DateTimeField | Account creation time |
| `updated_at` | DateTimeField | Last profile update |

### Category Model (`products.Category`)

| Field | Type | Description |
|-------|------|-------------|
| `name` | CharField(max=200, db_index=True) | Category name |
| `slug` | SlugField(max=200, unique=True) | URL-friendly slug |
| `description` | TextField | Category description |
| `image` | ImageField | Category image |

### Product Model (`products.Product`)

Main product entity with indexing for performance:

| Field | Type | Description |
|-------|------|-------------|
| `category` | ForeignKey | Related category |
| `name` | CharField(max=200, db_index=True) | Product name |
| `slug` | SlugField(max=200, db_index=True) | URL slug |
| `description` | TextField | Product description |
| `price` | DecimalField(max_digits=10) | Price in USD |
| `image` | ImageField | Primary product image |
| `images` | ManyToManyField | Additional images |
| `gender` | CharField(choices) | Men/Women/Unisex |
| `is_featured` | BooleanField | Featured flag |
| `is_active` | BooleanField | Active listing |
| `stock` | PositiveIntegerField | Inventory count |

**Indexes Defined:**
- `(id, slug)` - Composite for detail view lookups
- `name` - For search operations
- `-created_at` - For newest-first sorting

### Review Model (`products.Review`)

| Field | Type | Description |
|-------|------|-------------|
| `product` | ForeignKey | Reviewed product |
| `user` | ForeignKey | Review author |
| `rating` | PositiveIntegerField(1-5) | Star rating |
| `comment` | TextField | Review text |

### Order Model (`products.Order`)

| Field | Type | Description |
|-------|------|-------------|
| `user` | ForeignKey | Customer |
| `first_name`, `last_name` | CharField | Shipping name |
| `email` | EmailField | Contact email |
| `address`, `city`, `country`, `postal_code` | CharField | Shipping details |
| `phone` | CharField | Contact phone |
| `total_amount` | DecimalField | Order total |
| `status` | CharField(choices) | Order status |
| `notes` | TextField | Customer notes |

**Status Flow:** `pending` → `processing` → `shipped` → `delivered` (can be cancelled anytime)

### OrderItem Model (`products.OrderItem`)

| Field | Type | Description |
|-------|------|-------------|
| `order` | ForeignKey | Parent order |
| `product` | ForeignKey | Ordered product |
| `price` | DecimalField | Price at purchase time |
| `quantity` | PositiveIntegerField | Item quantity |

---

## API Endpoints

### Core App (`core/`)

| URL | View | Description |
|-----|------|-------------|
| `/` | `HomeView` | Home page with featured products |
| `/about/` | `AboutView` | About page |
| `/contact/` | `ContactView` | Contact form |

### Products App (`products/`)

| URL | View | Description |
|-----|------|-------------|
| `/products/` | `ProductListView` | All products (paginated) |
| `/products/category/<slug>/` | `ProductListView` | Filter by category |
| `/products/detail/<id>/<slug>/` | `ProductDetailView` | Product details |
| `/products/cart/` | `cart_view` | Shopping cart |
| `/products/add-to-cart/<id>/` | `add_to_cart` | Add to cart |
| `/products/update-cart/` | `update_cart` | Update cart quantity |
| `/products/remove-from-cart/<id>/` | `remove_from_cart` | Remove from cart |

### Users App (`users/`)

| URL | View | Description |
|-----|------|-------------|
| `/users/register/` | `RegisterView` | User registration |
| `/users/login/` | `login_view` | User login |
| `/users/logout/` | `logout_view` | User logout |
| `/users/profile/` | `profile_view` | User profile |

---

## Security Considerations

### Current Implementation

1. **Authentication**: Django's built-in session-based authentication
2. **CSRF Protection**: Enabled by default in Django forms
3. **Password Handling**: Uses Django's `UserCreationForm` with secure hashing
4. **SQL Injection Protection**: ORM prevents SQL injection
5. **XSS Protection**: Template auto-escaping enabled

### Recommended Improvements

```python
# 1. Add rate limiting to prevent brute force
# In settings.py
REST_FRAMEWORK = {
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle'
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '100/day',
        'user': '1000/day'
    }
}

# 2. Use Django's @require_http_methods for explicit method enforcement
from django.views.decorators.http import require_http_methods

@require_http_methods(["GET", "POST"])
def update_cart(request):
    ...

# 3. Add HTTPS enforcement in production
# In settings/prod.py
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# 4. Implement password strength validation
from django.contrib.auth.password_validation import validate_password
```

---

## Performance Optimizations

### Implemented Optimizations

1. **Query Optimization with `select_related`** (products/views.py:45):
   ```python
   Product.objects.filter(is_active=True).select_related('category')
   ```
   Eliminates N+1 queries when accessing category from each product.

2. **Query Optimization with `prefetch_related`** (products/views.py:115):
   ```python
   Product.objects.select_related('category').prefetch_related(
       'product_images', 
       'reviews__user'
   )
   ```
   Pre-fetches related images and reviews in single queries.

3. **Database Indexing** (products/models.py:84-88):
   ```python
   indexes = [
       models.Index(fields=['id', 'slug']),
       models.Index(fields=['name']),
       models.Index(fields=['-created_at']),
   ]
   ```
   Accelerates lookups and sorting operations.

4. **Session-based Cart**: No database queries for cart operations.

5. **Template Pagination**: 9 products per page reduces initial load.

### Additional Recommendations

```python
# 1. Add database query caching
from django.core.cache import cache

def get_categories():
    categories = cache.get('all_categories')
    if not categories:
        categories = Category.objects.all()
        cache.set('all_categories', categories, 3600)  # 1 hour
    return categories

# 2. Use only() and defer() to limit fields
Product.objects.only('id', 'name', 'price').filter(...)

# 3. Add pagination to related products query
Product.objects.filter(category=product.category).exclude(id=product.id)[:4]

# 4. Consider using django-debug-toolbar in development
# to identify N+1 queries and slow queries
```

---

## Code Quality & Improvements

### Current Strengths

- Clear separation of concerns with app structure
- Proper use of Django's class-based views
- Comprehensive docstrings in models and views
- Database indexes for common query patterns
- Query optimization with select_related/prefetch_related

### Suggested Improvements

#### 1. Error Handling
```python
# Add proper error handling in views
from django.core.exceptions import ValidationError
from django.db import IntegrityError

def add_to_cart(request, product_id):
    try:
        product = Product.objects.get(id=product_id, is_active=True)
    except Product.DoesNotExist:
        messages.error(request, 'Product not found.')
        return redirect('products:product_list')
```

#### 2. Form Validation
```python
# Add custom validators in forms
from django.core.validators import MinValueValidator

class CartUpdateForm(forms.Form):
    quantity = forms.IntegerField(
        min_value=1,
        max_value=99,
        validators=[MinValueValidator(1)]
    )
```

#### 3. Logging
```python
# Add logging for debugging
import logging
logger = logging.getLogger(__name__)

def add_to_cart(request, product_id):
    logger.info(f"User {request.user} added product {product_id} to cart")
```

#### 4. API Readiness
Consider adding Django REST Framework for future API needs:
```bash
pip install djangorestframework
```

#### 5. Testing
```python
# Example test case
from django.test import TestCase
from apps.products.models import Product, Category

class ProductModelTest(TestCase):
    def test_product_creation(self):
        category = Category.objects.create(name='Test', slug='test')
        product = Product.objects.create(
            name='Test Product',
            slug='test-product',
            category=category,
            price='19.99'
        )
        self.assertEqual(str(product), 'Test Product')
```

#### 6. Environment Configuration
```python
# Use python-dotenv for environment variables
# .env file
SECRET_KEY=your-secret-key
DEBUG=False
ALLOWED_HOSTS=example.com
DATABASE_URL=postgres://user:pass@localhost:5432/shop
```

---

## Conclusion

This Django e-commerce application follows best practices with proper model documentation, query optimization, and MVT architecture. The code is well-structured and maintainable. Key areas for future enhancement include:

1. Adding comprehensive test coverage
2. Implementing API endpoints with DRF
3. Adding caching layer for better performance
4. Enhancing security with rate limiting and HTTPS
5. Setting up CI/CD pipeline

For questions or contributions, please refer to the project repository.
