"""
Product models for the Zey Shop e-commerce application.

This module defines all data models for products, categories, reviews,
and orders in the e-commerce platform.
"""

from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Category(models.Model):
    """
    Product category model.
    
    Represents a product category with name, slug, and optional description.
    Used for organizing products into logical groups.
    """
    
    name = models.CharField(max_length=200, db_index=True)
    slug = models.SlugField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='categories/', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'
        ordering = ('name',)

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        """Generate URL for product list filtered by this category."""
        return reverse('products:product_list_by_category', args=[self.slug])


class Product(models.Model):
    """
    Main product model.
    
    Represents a sellable product with pricing, inventory, and categorization.
    Supports multiple images and customer reviews.
    
    Indexes:
        - (id, slug): Composite index for detail view lookups
        - name: Single index for search operations
        - -created_at: Index for sorting by newest first
    
    Relationships:
        - Category (FK): One-to-Many with products
        - ProductImage (M2M): Multiple images per product
        - Review (Reverse FK): Multiple reviews per product
        - OrderItem (Reverse FK): Multiple order items per product
    """
    
    GENDER_CHOICES = [
        ('men', "Men's"),
        ('women', "Women's"),
        ('unisex', 'Unisex'),
    ]

    category = models.ForeignKey(Category, related_name='products', on_delete=models.CASCADE)
    name = models.CharField(max_length=200, db_index=True)
    slug = models.SlugField(max_length=200, db_index=True)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='products/', blank=True)
    images = models.ManyToManyField('ProductImage', blank=True, related_name='product_images')
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, default='unisex')
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    stock = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Product'
        verbose_name_plural = 'Products'
        ordering = ('-created_at',)
        indexes = [
            models.Index(fields=['id', 'slug']),
            models.Index(fields=['name']),
            models.Index(fields=['-created_at']),
        ]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        """Generate URL for product detail page."""
        return reverse('products:product_detail', args=[self.id, self.slug])

    def save(self, *args, **kwargs):
        """Auto-generate slug from name if not provided."""
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    @property
    def average_rating(self):
        """Calculate average rating from all reviews. Returns 0 if no reviews."""
        reviews = self.reviews.all()
        if reviews:
            return sum(review.rating for review in reviews) / len(reviews)
        return 0

    @property
    def review_count(self):
        """Return total number of reviews for this product."""
        return self.reviews.count()


class ProductImage(models.Model):
    """Additional product images for galleries."""
    
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='product_images')
    image = models.ImageField(upload_to='products/')
    alt_text = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Product Image'
        verbose_name_plural = 'Product Images'

    def __str__(self):
        return f"Image for {self.product.name}"


class Review(models.Model):
    """
    Product review model.
    
    Allows authenticated users to submit ratings (1-5) and comments.
    One review per user per product (enforced by update_or_create in view).
    """
    
    product = models.ForeignKey(Product, related_name='reviews', on_delete=models.CASCADE)
    user = models.ForeignKey('users.User', related_name='reviews', on_delete=models.CASCADE)
    rating = models.PositiveIntegerField(choices=[(i, i) for i in range(1, 6)])
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Review'
        verbose_name_plural = 'Reviews'
        ordering = ('-created_at',)

    def __str__(self):
        return f"Review by {self.user.username} for {self.product.name}"


class Order(models.Model):
    """
    Customer order model.
    
    Represents a completed or pending order with customer shipping
    information and order status.
    
    Status Flow: pending -> processing -> shipped -> delivered
    (can be cancelled at any point)
    """
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey('users.User', related_name='orders', on_delete=models.CASCADE)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField()
    address = models.CharField(max_length=250)
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    phone = models.CharField(max_length=20)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Order'
        verbose_name_plural = 'Orders'
        ordering = ('-created_at',)

    def __str__(self):
        return f"Order #{self.id} by {self.user.username}"


class OrderItem(models.Model):
    """
    Individual item within an order.
    
    Links a product to an order with specific quantity and price.
    Price is captured at time of purchase for historical accuracy.
    """
    
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        verbose_name = 'Order Item'
        verbose_name_plural = 'Order Items'

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"

    @property
    def total(self):
        """Calculate total price for this order item."""
        return self.price * self.quantity
