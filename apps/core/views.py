"""
Core application views.

This module contains the main views for the e-commerce site including
home page, about page, and contact form handling.
"""

from django.shortcuts import render
from django.views.generic import TemplateView
from django.contrib import messages
from apps.products.models import Category, Product


class HomeView(TemplateView):
    """
    Home page view displaying featured products and categories.

    Uses Django's TemplateView for simple template rendering with
    additional context data for featured products and categories.

    Inherits:
        TemplateView: Django's generic view for rendering templates.

    Context:
        categories: Top 3 categories for navigation/display.
        featured_products: Active featured products (up to 6).

    Template:
        core/home.html: Main landing page template.

    Query Optimization:
        Uses filter() with is_active=True to exclude inactive products.
        Limits query results with slicing for performance.
    """

    template_name = 'core/home.html'

    def get_context_data(self, **kwargs):
        """
        Build context data for the home page template.

        Retrieves featured products and categories to display
        on the home page.

        Args:
            **kwargs: Additional keyword arguments from parent class.

        Returns:
            dict: Context dictionary with categories and featured_products.
        """
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()[:3]
        context['featured_products'] = Product.objects.filter(is_featured=True, is_active=True)[:6]
        return context


class AboutView(TemplateView):
    """
    About page view for displaying store information.

    Renders the static about page with store description,
    mission statement, and other informational content.

    Template:
        core/about.html: Static about page template.
    """

    template_name = 'core/about.html'


class ContactView(TemplateView):
    """
    Contact page view with form handling.

    Displays a contact form and processes form submissions.
    On POST, validates and displays a success message.

    Inherits:
        TemplateView: Django's generic view for rendering templates.

    Methods:
        post(): Handle contact form submission.

    Template:
        core/contact.html: Contact form template.

    Note:
        - Currently displays success message without saving to database
        - In production, should integrate with email service or CRM
        - Form data includes name, email, subject, and message
    """

    template_name = 'core/contact.html'

    def post(self, request, *args, **kwargs):
        """
        Process contact form submission.

        Extracts form data from POST request and displays a
        confirmation message to the user.

        Args:
            request: HttpRequest object with POST data.
            *args: Variable positional arguments.
            **kwargs: Variable keyword arguments.

        Returns:
            HttpResponse: Re-renders contact template with success message.
        """
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        
        messages.success(request, f'Thank you {name}! Your message has been received. We will contact you at {email} soon.')
        return render(request, self.template_name)
