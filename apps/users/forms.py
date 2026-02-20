"""
User authentication and registration forms.

This module defines forms for user registration and login,
extending Django's built-in authentication forms with
custom styling and validation.
"""

from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User


class UserRegistrationForm(UserCreationForm):
    """
    User registration form extending Django's UserCreationForm.

    Collects all required fields for user registration including
    username, email, name, and password confirmation. Uses custom
    styling with Bootstrap classes for consistent UI appearance.

    Inherits:
        UserCreationForm: Django's built-in user creation form
                         with password validation.

    Attributes:
        email (EmailField): User's email address (required).
        first_name (CharField): User's first name (required).
        last_name (CharField): User's last name (required).

    Fields:
        - username: Unique identifier for the user
        - email: User's email address
        - first_name: User's first name
        - last_name: User's last name
        - password1: Initial password input
        - password2: Password confirmation

    Validation:
        - Username must be unique (enforced by model)
        - Email must be unique (enforced by model)
        - Passwords must match
        - Password meets Django's complexity requirements
    """

    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={
        'class': 'form-control',
        'placeholder': 'Email'
    }))
    first_name = forms.CharField(max_length=30, required=True, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'First Name'
    }))
    last_name = forms.CharField(max_length=30, required=True, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Last Name'
    }))

    class Meta:
        """Meta configuration for UserRegistrationForm."""
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'password1', 'password2')
    
    def __init__(self, *args, **kwargs):
        """
        Initialize the form with custom widget styling.

        Applies Bootstrap form-control class to all form fields
        for consistent styling across the registration form.

        Args:
            *args: Variable positional arguments passed to parent.
            **kwargs: Variable keyword arguments passed to parent.
        """
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Username'})
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Password'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirm Password'})

    def save(self, commit=True):
        """
        Save the user instance with additional fields.

        Overrides parent method to set email, first_name, and last_name
        before saving the user instance to the database.

        Args:
            commit (bool): Whether to save to database immediately.
                          If False, returns unsaved model instance.

        Returns:
            User: The created user instance.
        """
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        if commit:
            user.save()
        return user


class UserLoginForm(AuthenticationForm):
    """
    User login form extending Django's AuthenticationForm.

    Provides styled username and password fields for user
    authentication with Bootstrap styling.

    Inherits:
        AuthenticationForm: Django's built-in authentication form.

    Attributes:
        username (CharField): User's username for authentication.
        password (CharField): User's password for verification.

    Note:
        - Uses widget attrs for Bootstrap styling
        - Password field uses PasswordInput widget
        - Username field uses TextInput widget
    """

    username = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Username'
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Password'
    }))
