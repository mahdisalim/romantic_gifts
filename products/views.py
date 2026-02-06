from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from .models import Product, Category


def product_list(request):
    products = Product.objects.filter(is_active=True).order_by('-created_at')
    categories = Category.objects.filter(is_active=True, parent=None)
    
    category_slug = request.GET.get('category')
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(categories=category)
    
    return render(request, 'products/list.html', {
        'products': products,
        'categories': categories,
    })


def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug, is_active=True)
    products = Product.objects.filter(categories=category, is_active=True)
    
    return render(request, 'products/category_detail.html', {
        'category': category,
        'products': products,
    })


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    
    return render(request, 'products/detail.html', {
        'product': product,
    })


def search(request):
    query = request.GET.get('q', '')
    products = Product.objects.filter(is_active=True)
    
    if query:
        products = products.filter(
            Q(translations__name__icontains=query) |
            Q(translations__description__icontains=query) |
            Q(sku__icontains=query)
        ).distinct()
    
    return render(request, 'products/search.html', {
        'products': products,
        'query': query,
    })
