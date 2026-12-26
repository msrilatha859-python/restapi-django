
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

admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(Payment)
