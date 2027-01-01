from django.contrib import admin
from .models import *

from django.contrib import admin
from django import forms
from django.utils.html import format_html

from .models import (
    Brand,
    Categories,
    SubCategory,
    StrapType,
    Products,
    ProductImage,
)


# ==========================
# PRODUCT FORM
# ==========================

class ProductAdminForm(forms.ModelForm):

    class Meta:
        model = Products
        fields = "__all__"

    def clean(self):
        cleaned_data = super().clean()

        category = cleaned_data.get("category")
        subcategory = cleaned_data.get("subcategory")

        if category and subcategory:
            if subcategory.category_id != category.pk:
                self.add_error(
                    "subcategory",
                    "Selected subcategory does not belong "
                    "to the selected category."
                )

        return cleaned_data


# ==========================
# BRAND ADMIN
# ==========================

@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "logo_preview",
        "is_active",
    )

    list_filter = ("is_active",)

    search_fields = ("name",)

    prepopulated_fields = {
        "slug": ("name",)
    }

    list_editable = ("is_active",)

    @admin.display(description="Logo")
    def logo_preview(self, obj):
        if obj.logo:
            return format_html(
                '<img src="{}" width="80" '
                'style="object-fit:contain;" />',
                obj.logo.url
            )
        return "-"


# ==========================
# CATEGORY ADMIN
# ==========================

@admin.register(Categories)
class CategoriesAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "image_preview",
        "is_active",
    )

    list_filter = ("is_active",)

    search_fields = ("name",)

    prepopulated_fields = {
        "slug": ("name",)
    }

    list_editable = ("is_active",)

    @admin.display(description="Image")
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" width="70" '
                'style="border-radius:6px;" />',
                obj.image.url
            )
        return "-"


# ==========================
# SUBCATEGORY ADMIN
# ==========================

@admin.register(SubCategory)
class SubCategoryAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "category",
        "is_active",
    )

    list_filter = (
        "category",
        "is_active",
    )

    search_fields = (
        "name",
        "category__name",
    )

    list_editable = ("is_active",)

    prepopulated_fields = {
        "slug": ("name",)
    }


# ==========================
# STRAP TYPE ADMIN
# ==========================

@admin.register(StrapType)
class StrapTypeAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "is_active",
    )

    list_filter = ("is_active",)

    search_fields = ("name",)

    prepopulated_fields = {
        "slug": ("name",)
    }


# ==========================
# PRODUCT IMAGE INLINE
# ==========================

class ProductImageInline(admin.TabularInline):

    model = ProductImage
    fk_name = "product"

    extra = 3

    fields = (
        "image",
        "is_primary",
        "sort_order",
        "alt_text",
    )

    


# ==========================
# PRODUCT ADMIN
# ==========================

@admin.register(Products)
class ProductsAdmin(admin.ModelAdmin):

    form = ProductAdminForm

    inlines = [ProductImageInline]

    list_display = (
        "product_id",
        "product_image",
        "name",
        "category",
        "subcategory",
        "price",
        "stock",
        "gender",
        "is_best_seller",
        "is_active",
    )

    list_filter = (
        "category",
        "subcategory",
        "gender",
        "strap_type",
        "is_best_seller",
        "is_active",
    )

    search_fields = (
        "product_id",
        "name",
        "description",
        "category__name",
        "subcategory__name",
    )


    readonly_fields = (
        "product_id",
    )

    prepopulated_fields = {
        "slug": ("name",)
    }

    fieldsets = (

        ("Product Information", {
            "fields": (
                "product_id",
                "name",
                "slug",
                "description",
                "category",
                "subcategory",
                "gender",
                "color",
            )
        }),

        ("Watch Specifications", {
            "classes": ("collapse",),
            "fields": (
                "strap_type",
            )
        }),

        ("Goggles Specifications", {
            "classes": ("collapse",),
            "fields": (
                "frame_material",
                "frame_shape",
                "lens_color",
                "lens_type",
                "uv_protection",
            )
        }),

        ("Jewellery Specifications", {
            "classes": ("collapse",),
            "fields": (
                "base_material",
                "gold_plating",
                "jewellery_size",
                "weight",
            )
        }),

        ("Pricing and Inventory", {
            "fields": (
                "actual_price",
                "price",
                "stock",
            )
        }),

        ("Product Media", {
            "fields": (
                "video",
            )
        }),

        ("Product Status", {
            "fields": (
                "is_best_seller",
                "is_active",
            )
        }),
    )

    @admin.display(description="Image")
    def product_image(self, obj):
        image = obj.primary_image

        if image and image.image:
            return format_html(
                '<img src="{}" width="60" height="60" '
                'style="object-fit:contain; '
                'border-radius:5px;" />',
                image.image.url
            )

        return "-"

    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            "category",
            "subcategory",
            "strap_type",
        ).prefetch_related("images")

@admin.register(WatchType)
class WatchTypeAdmin(admin.ModelAdmin):
    list_display = ['id','name','slug','is_active']
