from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView
from django.contrib import messages
from django.db.models import Q
from .models import Category, Product, Review


class ProductListView(ListView):
    model = Product
    template_name = 'products/product_list.html'
    context_object_name = 'products'
    paginate_by = 9

    def get_queryset(self):
        queryset = Product.objects.filter(is_active=True).select_related('category')
        
        category_slug = self.kwargs.get('category_slug')
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)
        
        gender = self.request.GET.get('gender')
        if gender:
            queryset = queryset.filter(gender=gender)
        
        search = self.request.GET.get('q')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | 
                Q(description__icontains=search)
            )
        
        sort = self.request.GET.get('sort')
        if sort == 'price_asc':
            queryset = queryset.order_by('price')
        elif sort == 'price_desc':
            queryset = queryset.order_by('-price')
        elif sort == 'name':
            queryset = queryset.order_by('name')
        
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['current_category'] = self.kwargs.get('category_slug')
        context['current_gender'] = self.request.GET.get('gender')
        context['current_sort'] = self.request.GET.get('sort', 'featured')
        return context


class ProductDetailView(DetailView):
    model = Product
    template_name = 'products/product_detail.html'
    context_object_name = 'product'
    pk_url_kwarg = 'product_id'

    def get_queryset(self):
        return Product.objects.select_related('category').prefetch_related('product_images', 'reviews__user')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        product = self.object
        context['related_products'] = Product.objects.filter(
            category=product.category
        ).exclude(id=product.id)[:4]
        context['reviews'] = product.reviews.all()[:5]
        
        if self.request.user.is_authenticated:
            user_review = product.reviews.filter(user=self.request.user).first()
            context['user_review'] = user_review
        
        return context

    def post(self, request, *args, **kwargs):
        product = self.get_object()
        
        if not request.user.is_authenticated:
            messages.warning(request, 'Please login to write a review.')
            return redirect('users:login')
        
        rating = request.POST.get('rating')
        comment = request.POST.get('comment')
        
        if rating and comment:
            Review.objects.update_or_create(
                user=request.user,
                product=product,
                defaults={'rating': int(rating), 'comment': comment}
            )
            messages.success(request, 'Your review has been submitted!')
        
        return redirect('products:product_detail', product_id=product.id, slug=product.slug)


def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    quantity = int(request.POST.get('quantity', 1))
    
    cart = request.session.get('cart', [])
    
    found = False
    for item in cart:
        if item['product_id'] == product_id:
            item['quantity'] += quantity
            found = True
            break
    
    if not found:
        cart.append({
            'product_id': product.id,
            'name': product.name,
            'price': str(product.price),
            'quantity': quantity,
            'image': product.image.url if product.image else '',
        })
    
    request.session['cart'] = cart
    messages.success(request, f'{product.name} added to cart!')
    
    next_url = request.POST.get('next', request.META.get('HTTP_REFERER', '/'))
    return redirect(next_url)


def cart_view(request):
    cart = request.session.get('cart', [])
    for item in cart:
        item['total'] = float(item['price']) * item['quantity']
    total = sum(float(item['price']) * item['quantity'] for item in cart)
    return render(request, 'products/cart.html', {'cart': cart, 'total': total})


def update_cart(request):
    if request.method == 'POST':
        cart = request.session.get('cart', [])
        product_id = int(request.POST.get('product_id'))
        quantity = int(request.POST.get('quantity'))
        
        for item in cart:
            if item['product_id'] == product_id:
                if quantity > 0:
                    item['quantity'] = quantity
                else:
                    cart.remove(item)
                break
        
        request.session['cart'] = cart
    
    return redirect('products:cart')


def remove_from_cart(request, product_id):
    cart = request.session.get('cart', [])
    cart = [item for item in cart if item['product_id'] != product_id]
    request.session['cart'] = cart
    messages.success(request, 'Item removed from cart!')
    return redirect('products:cart')
