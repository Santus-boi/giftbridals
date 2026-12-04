from django.shortcuts import render

from .models import Category, Product, Testimonial


def home(request):
    context = {
        "categories": Category.objects.all(),
        "featured": Product.objects.filter(featured=True, in_stock=True).prefetch_related("images")[:8],
        "testimonials": Testimonial.objects.all()[:6],
    }
    return render(request, "shop/home.html", context)
