from django.conf import settings
from decimal import Decimal

from django.core.validators import FileExtensionValidator, MinValueValidator
from django.db import models


class Product(models.Model):
    DEPARTMENTS = [('women', 'Women'), ('men', 'Men')]
    STYLES = [(s, s) for s in ('Luxury', 'Essentials', 'Premium', 'Streetwear')]
    STYLE_ZH = dict(Luxury='奢华', Essentials='简约', Premium='臻选', Streetwear='街头')

    name = models.CharField('English name', max_length=140)
    name_zh = models.CharField('Chinese name', max_length=140)
    department = models.CharField(max_length=12, choices=DEPARTMENTS)
    style = models.CharField('collection', max_length=25, choices=STYLES)
    usd = models.DecimalField('USD price', max_digits=9, decimal_places=2,
                              validators=[MinValueValidator(Decimal('0.01'))])
    cny = models.DecimalField('CNY price', max_digits=9, decimal_places=2,
                              validators=[MinValueValidator(Decimal('0.01'))])
    photo = models.ImageField(upload_to='products/', blank=True,
                              validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp'])],
                              help_text='Upload a JPG, PNG or WebP. Leave blank to keep a sample photo.')
    sample_photo = models.CharField(max_length=100, editable=False, blank=True)
    visible = models.BooleanField('Show in store', default=True)

    class Meta:
        ordering = ['pk']

    def __str__(self):
        return self.name


class WishlistItem(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                              related_name="wishlist_items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    added = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-added", "-pk"]
        constraints = [
            models.UniqueConstraint(fields=["owner", "product"], name="one_saved_product_per_user"),
        ]


class Order(models.Model):
    """Local demo orders. No payment credentials or real addresses are stored."""
    STAGES = [('placed', 'Placed'), ('packing', 'Packing'),
              ('shipped', 'Shipped'), ('delivered', 'Delivered')]
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    reference = models.UUIDField(unique=True, editable=False)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    currency = models.CharField(max_length=3, choices=[('USD', 'USD'), ('CNY', 'CNY')])
    total = models.DecimalField(max_digits=16, decimal_places=2)
    destination = models.CharField('Demo address', max_length=20,
                                   choices=[('city', 'City apartment'), ('campus', 'Campus residence')])
    status = models.CharField(max_length=12, choices=STAGES, default='placed')

    class Meta:
        ordering = ['-created']

    def __str__(self):
        return f'VL-{self.pk:05d}'


class OrderLine(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='lines')
    name = models.CharField(max_length=140)
    name_zh = models.CharField(max_length=140)
    size = models.CharField(max_length=8)
    quantity = models.PositiveSmallIntegerField()
    unit_price = models.DecimalField(max_digits=9, decimal_places=2)

    def __str__(self):
        return self.name
