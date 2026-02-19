from django.shortcuts import render
from django.views.generic import TemplateView
from django.contrib import messages
from apps.products.models import Category, Product


class HomeView(TemplateView):
    template_name = 'core/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()[:3]
        context['featured_products'] = Product.objects.filter(is_featured=True, is_active=True)[:6]
        return context


class AboutView(TemplateView):
    template_name = 'core/about.html'


class ContactView(TemplateView):
    template_name = 'core/contact.html'

    def post(self, request, *args, **kwargs):
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        
        messages.success(request, f'Thank you {name}! Your message has been received. We will contact you at {email} soon.')
        return render(request, self.template_name)
