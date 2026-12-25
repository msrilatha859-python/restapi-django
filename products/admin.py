
import cloudinary.uploader

from django import forms
from django.contrib import admin
from .models import Product, Order, OrderItem, Payment


class ProductAdminForm(forms.ModelForm):
    image = forms.URLField(required=False)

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



@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    form = ProductAdminForm
    list_display = ("id", "name", "price", "is_featured")
    search_fields = ("name",)
    list_filter = ("is_featured",)


admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(Payment)
