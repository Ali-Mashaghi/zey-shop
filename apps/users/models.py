"""
User models module.

This module defines the custom User model that extends Django's AbstractUser
to provide additional fields for e-commerce functionality.
"""

from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """
    Custom user model extending Django's AbstractUser.

    Extends the default Django user model to include additional profile
    information commonly needed for e-commerce applications.

    Attributes:
        phone (CharField): User's phone number for order notifications.
        address (CharField): Primary shipping address.
        city (CharField): City for shipping/billing purposes.
        country (CharField): Country for shipping/billing purposes.
        postal_code (CharField): Postal/zip code for shipping.
        avatar (ImageField): User profile picture.
        created_at (DateTimeField): Timestamp when the user account was created.
        updated_at (DateTimeField): Timestamp of the last profile update.

    Example:
        >>> user = User.objects.create_user(
        ...     username='johndoe',
        ...     email='john@example.com',
        ...     password='securepassword',
        ...     phone='+1234567890',
        ...     city='New York'
        ... )
    """

    phone = models.CharField(max_length=20, blank=True)
    address = models.CharField(max_length=250, blank=True)
    city = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        """Meta options for User model."""
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        """Return the username as the string representation."""
        return self.username
