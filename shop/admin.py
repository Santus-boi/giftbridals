
from django.contrib import admin

from .models import (
    Category,
    DeliveryFee,
    Order,
    OrderItem,
    Product,
    ProductImage,
    Testimonial,
)


admin.site.site_header = "Gift Bridals Enterprise"
admin.site.site_title = "Gift Bridals Admin"
admin.site.index_title = "Manage your shop"


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 3


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "category",
        "price",
        "in_stock",
        "featured",
    )
    list_filter = ("category", "in_stock", "featured")
    list_editable = ("price", "in_stock", "featured")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [ProductImageInline]


@admin.register(DeliveryFee)
class DeliveryFeeAdmin(admin.ModelAdmin):
    list_display = ("state", "amount", "is_active", "updated")
    list_filter = ("is_active",)
    list_editable = ("amount", "is_active")
    search_fields = ("state",)
    ordering = ("state",)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product", "quantity", "price")
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "customer_name",
        "phone",
        "delivery_state",
        "payment_method",
        "payment_status",
        "status",
        "subtotal",
        "delivery_fee",
        "total",
        "created",
    )

    list_filter = (
        "status",
        "payment_status",
        "payment_method",
        "delivery_state",
    )

    search_fields = (
        "customer_name",
        "phone",
        "email",
        "paystack_reference",
    )

    readonly_fields = (
        "payment_status",
        "subtotal",
        "delivery_fee",
        "commission",
        "total",
        "paystack_reference",
        "payment_channel",
        "paid_at",
        "created",
    )

    list_editable = ("status",)
    inlines = [OrderItemInline]


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ("name", "rating")
