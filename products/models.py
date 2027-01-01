import random
from django.db import models
from customers.models import BaseModel
from django.utils.text import slugify

def generate_code(prefix, digits=6):
    return f"{prefix}{random.randint(10 ** (digits - 1), 10 ** digits - 1)}"

class Brand(BaseModel):

    name = models.CharField(max_length=150, unique=True)
    slug = models.SlugField(max_length=180,unique=True, blank=True)
    logo = models.ImageField( upload_to="brands/logos/", null=True,blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Brand"
        verbose_name_plural = "Brands"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class Categories(BaseModel):
    name = models.CharField(max_length=100, unique=True)
    image = models.ImageField(upload_to="categories/", null=True, blank=True)
    slug = models.SlugField(unique=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "category"
        
    def __str__(self):
        return self.name

class SubCategory(models.Model):
    category = models.ForeignKey(
        Categories,
        on_delete=models.CASCADE,
        related_name="subcategories"
    )
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=150, unique=True)
    image = models.ImageField(
        upload_to="subcategories/",
        blank=True,
        null=True
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["category", "name"]
        verbose_name_plural = "Sub Categories"
        constraints = [
            models.UniqueConstraint(
                fields=["category", "name"],
                name="unique_product_subcategory"
            )
        ]

    def __str__(self):
        return f"{self.category.name} - {self.name}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(
                f"{self.category.name}-{self.name}"
            )
        super().save(*args, **kwargs)



class WatchType(BaseModel):
    name = models.CharField(max_length=100, unique=True)
    image = models.ImageField(upload_to="watch-type/", null=True, blank=True)
    slug = models.SlugField(unique=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class StrapType(BaseModel):
    name = models.CharField(max_length=100, unique=True)
    image = models.ImageField(upload_to="strap-type/", null=True, blank=True)
    slug = models.SlugField(unique=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class Products(BaseModel):
    GENDER_CHOICES = [
        ("men", "Men"),
        ("women", "Women"),
        ("unisex", "Unisex"),
        ("kids", "Kids"),
    ]
    product_id = models.CharField(max_length=20, unique=True, editable=False)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.ForeignKey(Categories, on_delete=models.PROTECT, related_name="products")
    subcategory = models.ForeignKey(
        SubCategory,
        on_delete=models.PROTECT,
        related_name="subcategory_products",
        blank=True,
        null=True
    )
    watch_type = models.ForeignKey(WatchType, null=True, blank=True, on_delete=models.PROTECT, related_name="products")
    strap_type = models.ForeignKey(StrapType, null=True, blank=True, on_delete=models.PROTECT, related_name="products")
    gender = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES,
        default="unisex"
    )
    # ==========================
    # GOGGLES SPECIFICATIONS
    # ==========================

    frame_material = models.CharField(
        max_length=100,
        blank=True
    )

    frame_shape = models.CharField(
        max_length=100,
        blank=True
    )

    lens_color = models.CharField(
        max_length=100,
        blank=True
    )

    lens_type = models.CharField(
        max_length=100,
        blank=True
    )

    uv_protection = models.CharField(
        max_length=100,
        blank=True
    )

    # ==========================
    # JEWELLERY SPECIFICATIONS
    # ==========================

    base_material = models.CharField(
        max_length=100,
        blank=True
    )

    gold_plating = models.CharField(
        max_length=100,
        blank=True
    )

    jewellery_size = models.CharField(
        max_length=100,
        blank=True
    )

    weight = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Weight in grams"
    )

    actual_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    slug = models.SlugField(max_length=220,unique=True, null=True, blank=True)
    color = models.TextField(blank=True)
    video = models.FileField(upload_to="products/videos/", blank=True, null=True)
    is_best_seller = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "product"
        ordering = ["-created_at"]

    @property
    def primary_image(self):
        return self.images.filter(is_primary=True).first()
        
    def save(self, *args, **kwargs):
        if not self.product_id:
            while True:
                code = generate_code("PRD", 6)

                if not Products.objects.filter(
                    product_id=code
                ).exists():
                    self.product_id = code
                    break

        if not self.slug:
            base_slug = slugify(self.name) or "product"
            slug = base_slug
            counter = 1

            while Products.objects.exclude(
                pk=self.pk
            ).filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1

            self.slug = slug

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.product_id} - {self.name}"

class ProductImage(BaseModel):
    product = models.ForeignKey(Products, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="products/")
    is_primary = models.BooleanField(default=False)
    sort_order = models.PositiveIntegerField(default=0)
    alt_text = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = "product_image"
        ordering = ["sort_order", "-created_at"]

    def __str__(self):
        return f"{self.product.product_id} - Image"
