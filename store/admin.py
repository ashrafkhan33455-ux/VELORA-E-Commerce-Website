from django import forms
from django.contrib import admin
from .models import Product


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = '__all__'

    def clean_photo(self):
        image = self.cleaned_data.get('photo')
        if not image and not self.instance.sample_photo:
            raise forms.ValidationError('Please choose a product photo.')
        if image and image.size > 5 * 1024 * 1024:
            raise forms.ValidationError('Choose an image up to 5 MB.')
        return image


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    form = ProductForm
    list_display = ('name', 'name_zh', 'department', 'style', 'usd', 'cny', 'visible')
    list_filter = ('visible', 'department', 'style')
    search_fields = ('name', 'name_zh')
    fields = (('name', 'name_zh'), ('department', 'style'), ('usd', 'cny'), 'photo', 'visible')


admin.site.site_header = 'VELORA administration'
admin.site.site_title = 'VELORA'


from .models import Order, OrderLine


class LineInline(admin.TabularInline):
    model = OrderLine
    fields = readonly_fields = ('name', 'name_zh', 'size', 'quantity', 'unit_price')
    extra = 0
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'owner', 'created', 'total', 'currency', 'status')
    search_fields = ('owner__username', '=id')
    list_filter = ('status', 'currency')
    readonly_fields = ('owner', 'created', 'updated', 'total', 'currency', 'destination')
    fields = ('owner', 'created', 'updated', 'total', 'currency', 'destination', 'status')
    inlines = (LineInline,)

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
