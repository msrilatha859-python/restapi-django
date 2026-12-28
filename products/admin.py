
import cloudinary.uploader
from django.utils.html import format_html

from django import forms
from django.contrib import admin
from .models import Product, Order, OrderItem, Payment


class ProductAdminForm(forms.ModelForm):    
    image = forms.URLField(
    required=False,
    disabled=True,
    label="Cloudinary Image URL"
)

    image_upload = forms.ImageField(
        required=False,
        label="Upload Product Image"
    )

    class Meta:
        model = Product
        fields = "__all__"

    def clean(self):
        cleaned_data = super().clean()

        image_url = cleaned_data.get("image")
        uploaded_image = cleaned_data.get("image_upload")

        if not image_url and not uploaded_image:
            raise forms.ValidationError(
                "Please enter an image URL or upload a product image."
            )

        return cleaned_data

    def save(self, commit=True):
        product = super().save(commit=False)

        uploaded_image = self.cleaned_data.get("image_upload")

        if uploaded_image:
            result = cloudinary.uploader.upload(
                uploaded_image,
                folder="brewcart/products"
            )
            product.image = result["secure_url"]

        if commit:
            product.save()
            self.save_m2m()

        return product
   
    def clean_image_upload(self):
        image = self.cleaned_data.get("image_upload")

        if image:
            if image.size > 5 * 1024 * 1024:
                raise forms.ValidationError(
                    "Image size should not exceed 5 MB."
                )

        return image

class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0
    can_delete = False

    readonly_fields = (
        "amount",
        "payment_method",
        "status",
        "transaction_id",
        "created_at",
    )

    def has_add_permission(self, request, obj=None):
        return False
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    form = ProductAdminForm

    list_display = ("id", "name", "price", "is_featured")
    search_fields = ("name",)
    list_filter = ("is_featured",)

    readonly_fields = ("image_preview",)

    def image_preview(self, obj):
        if obj and obj.image:
            return format_html(
                '<img src="{}" width="150" height="150" style="object-fit:contain;" />',
                obj.image
            )
        return "No image uploaded"

    image_preview.short_description = "Current Product Image"

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    can_delete = False
    readonly_fields = (
        "product",
        "quantity",
        "price",
    )

    def has_add_permission(self, request, obj=None):
        return False

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "full_name",
        "email",
        "phone",
        "total_amount",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
        "created_at",
    )

    search_fields = (
        "full_name",
        "email",
        "phone",
        "id",
    )

    ordering = ("-created_at",)

    list_per_page = 20

    actions = [
        "mark_as_confirmed",
        "mark_as_processing",
        "mark_as_shipped",
        "mark_as_delivered",
        "mark_as_cancelled",
    ]
   
    inlines = [
        OrderItemInline,
        PaymentInline,
    ]
    @admin.action(description="Mark selected orders as Confirmed")
    def mark_as_confirmed(self, request, queryset):
        updated = queryset.update(status="Confirmed")
        self.message_user(request, f"{updated} orders marked as Confirmed.")

    @admin.action(description="Mark selected orders as Processing")
    def mark_as_processing(self, request, queryset):
        updated = queryset.update(status="Processing")
        self.message_user(request, f"{updated} orders marked as Processing.")

    @admin.action(description="Mark selected orders as Shipped")
    def mark_as_shipped(self, request, queryset):
        updated = queryset.update(status="Shipped")
        self.message_user(request, f"{updated} orders marked as Shipped.")

    @admin.action(description="Mark selected orders as Delivered")
    def mark_as_delivered(self, request, queryset):
        updated = queryset.update(status="Delivered")
        self.message_user(request, f"{updated} orders marked as Delivered.")

    @admin.action(description="Mark selected orders as Cancelled")
    def mark_as_cancelled(self, request, queryset):
        updated = queryset.update(status="Cancelled")
        self.message_user(request, f"{updated} orders marked as Cancelled.")
admin.site.register(OrderItem)
admin.site.register(Payment)