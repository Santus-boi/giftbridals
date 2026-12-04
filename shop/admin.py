from django.contrib import admin

from .models import Category, Order, OrderItem, Product, ProductImage, Testimonial

admin.site.site_header = "Gift Bridals Enterprise"
admin.site.site_title = "Gift Bridals Admin"
admin.site.index_title = "Manage your shop"


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 3  # shows 3 empty photo slots; click "Add another" for more


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "in_stock", "featured")
    list_filter = ("category", "in_stock", "featured")
    list_editable = ("price", "in_stock", "featured")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [ProductImageInline]


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product", "quantity", "price")
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "customer_name", "phone", "payment_method",
                    "payment_status", "status", "total", "created")
    list_filter = ("status", "payment_status", "payment_method")
    list_editable = ("payment_status", "status")
    search_fields = ("customer_name", "phone", "email")
    inlines = [OrderItemInline]


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ("name", "rating")
