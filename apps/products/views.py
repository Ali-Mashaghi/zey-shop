"""
Product views for the Zey Shop e-commerce application.

This module contains all views for product listing, detail, cart operations,
and review submission.
"""

from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView
from django.contrib import messages
from django.db.models import Q
from .models import Category, Product, Review


class ProductListView(ListView):
    """
    Product listing view with filtering and sorting.
    
    Displays paginated list of active products with support for:
    - Category filtering (via category_slug URL parameter)
    - Gender filtering (via GET parameter)
    - Search by name/description (via 'q' GET parameter)
    - Sorting by price/name (via 'sort' GET parameter)
    
    Query Optimization:
        - Uses select_related('category') to reduce N+1 queries
        - Filters only is_active=True products
    
    Pagination: 9 products per page
    """
    
    model = Product
    template_name = 'products/product_list.html'
    context_object_name = 'products'
    paginate_by = 9

    def get_queryset(self):
        """
        Build filtered queryset based on URL parameters.
        
        Returns:
            QuerySet: Filtered and sorted Product queryset
        """
        # Start with active products, optimize with select_related
        queryset = Product.objects.filter(is_active=True).select_related('category')
        
        # Filter by category slug if provided in URL
        category_slug = self.kwargs.get('category_slug')
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)
        
        # Filter by gender if provided in GET params
        gender = self.request.GET.get('gender')
        if gender:
            queryset = queryset.filter(gender=gender)
        
        # Search in name and description
        search = self.request.GET.get('q')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | 
                Q(description__icontains=search)
            )
        
        # Apply sorting
        sort = self.request.GET.get('sort')
        if sort == 'price_asc':
            queryset = queryset.order_by('price')
        elif sort == 'price_desc':
            queryset = queryset.order_by('-price')
        elif sort == 'name':
            queryset = queryset.order_by('name')
        
        return queryset

    def get_context_data(self, **kwargs):
        """
        Add filter context for template rendering.
        
        Returns:
            dict: Context with categories and current filter values
        """
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['current_category'] = self.kwargs.get('category_slug')
        context['current_gender'] = self.request.GET.get('gender')
        context['current_sort'] = self.request.GET.get('sort', 'featured')
        return context


class ProductDetailView(DetailView):
    """
    Product detail view with reviews and related products.
    
    Displays full product information, reviews, and related products.
    Supports review submission via POST request.
    
    Query Optimization:
        - Uses select_related('category') for product
        - Uses prefetch_related for images and reviews with user data
    """
    
    model = Product
    template_name = 'products/product_detail.html'
    context_object_name = 'product'
    pk_url_kwarg = 'product_id'

    def get_queryset(self):
        """
        Optimize queryset with prefetching for related data.
        
        Returns:
            QuerySet: Product with prefetched images and reviews
        """
        return Product.objects.select_related('category').prefetch_related('product_images', 'reviews__user')

    def get_context_data(self, **kwargs):
        """
        Add related products and reviews to context.
        
        Returns:
            dict: Context with product, related products, and reviews
        """
        context = super().get_context_data(**kwargs)
        product = self.object
        
        # Get 4 related products from same category
        context['related_products'] = Product.objects.filter(
            category=product.category
        ).exclude(id=product.id)[:5]
        
        # Get recent reviews
        context['reviews'] = product.reviews.all()[:5]
        
        # Check if current user has already reviewed
        if self.request.user.is_authenticated:
            user_review = product.reviews.filter(user=self.request.user).first()
            context['user_review'] = user_review
        
        return context

    def post(self, request, *args, **kwargs):
        """
        Handle review submission.
        
        Creates or updates review for authenticated users.
        Redirects to login if user is not authenticated.
        """
        product = self.get_object()
        
        # Require authentication for reviews
        if not request.user.is_authenticated:
            messages.warning(request, 'Please login to write a review.')
            return redirect('users:login')
        
        rating = request.POST.get('rating')
        comment = request.POST.get('comment')
        
        # Create or update review (allows one review per user per product)
        if rating and comment:
            Review.objects.update_or_create(
                user=request.user,
                product=product,
                defaults={'rating': int(rating), 'comment': comment}
            )
            messages.success(request, 'Your review has been submitted!')
        
        return redirect('products:product_detail', product_id=product.id, slug=product.slug)


def add_to_cart(request, product_id):
    """
    Add product to shopping cart (session-based).
    
    Handles both adding new items and incrementing quantity
    for existing items. Uses session storage for cart persistence.
    
    Args:
        product_id: ID of product to add
        quantity: Quantity to add (defaults to 1)
        next: URL to redirect to after adding
    
    Returns:
        HttpResponseRedirect: Redirects to next URL or referer
    """
    product = get_object_or_404(Product, id=product_id)
    quantity = int(request.POST.get('quantity', 1))
    
    # Get cart from session, initialize empty list if not exists
    cart = request.session.get('cart', [])
    
    # Check if product already in cart
    found = False
    for item in cart:
        if item['product_id'] == product_id:
            item['quantity'] += quantity
            found = True
            break
    
    # Add new item if not found
    if not found:
        cart.append({
            'product_id': product.id,
            'name': product.name,
            'price': str(product.price),
            'quantity': quantity,
            'image': product.image.url if product.image else '',
        })
    
    # Save cart back to session
    request.session['cart'] = cart
    messages.success(request, f'{product.name} added to cart!')
    
    # Redirect to next URL or referer or home
    next_url = request.POST.get('next', request.META.get('HTTP_REFERER', '/'))
    return redirect(next_url)


def cart_view(request):
    """
    Display shopping cart contents.
    
    Calculates item totals and cart total.
    Uses session-based cart storage.
    
    Returns:
        HttpResponse: Rendered cart template
    """
    cart = request.session.get('cart', [])
    
    # Calculate total for each item
    for item in cart:
        item['total'] = float(item['price']) * item['quantity']
    
    # Calculate overall cart total
    total = sum(float(item['price']) * item['quantity'] for item in cart)
    
    return render(request, 'products/cart.html', {'cart': cart, 'total': total})


def update_cart(request):
    """
    Update quantity of cart item.
    
    Handles both quantity changes and item removal (if quantity=0).
    Only accepts POST requests.
    
    Returns:
        HttpResponseRedirect: Redirects to cart page
    """
    if request.method == 'POST':
        cart = request.session.get('cart', [])
        product_id = int(request.POST.get('product_id'))
        quantity = int(request.POST.get('quantity'))
        
        for item in cart:
            if item['product_id'] == product_id:
                if quantity > 0:
                    item['quantity'] = quantity
                else:
                    cart.remove(item)  # Remove if quantity is 0
                break
        
        request.session['cart'] = cart
    
    return redirect('products:cart')


def remove_from_cart(request, product_id):
    """
    Remove item from shopping cart.
    
    Args:
        product_id: ID of product to remove
    
    Returns:
        HttpResponseRedirect: Redirects to cart page
    """
    cart = request.session.get('cart', [])
    # Filter out the product to remove
    cart = [item for item in cart if item['product_id'] != product_id]
    request.session['cart'] = cart
    messages.success(request, 'Item removed from cart!')
    return redirect('products:cart')
