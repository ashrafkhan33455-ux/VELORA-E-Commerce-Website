"""Customer sign-in and a database-backed wishlist."""
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import override
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from .models import Product, WishlistItem
from .views import card, cart_data, preferences


def destination(request):
    # Return only to known store pages.
    code = request.GET.get('item', '')
    if code in ("checkout", "orders"):
        return reverse(code), code
    if code.isascii() and code.isdecimal() and len(code) <= 12:
        if Product.objects.filter(pk=int(code), visible=True).exists():
            return reverse('detail', args=[int(code)]), str(int(code))
    return reverse('wishlist'), ''


def account_form(request, register):
    prefs = preferences(request)
    target, item = destination(request)
    if request.user.is_authenticated:
        return redirect(target + '?' + prefs['query'])
    with override('zh-hans' if prefs['zh'] else 'en'):
        data = request.POST if request.method == 'POST' else None
        form = UserCreationForm(data) if register else AuthenticationForm(request, data=data)
        if data is not None and form.is_valid():
            user = form.save() if register else form.get_user()
            login(request, user)
            return redirect(target + '?' + prefs['query'])
        return render(request, 'store/account.html', {
            **prefs, **cart_data(request, prefs), 'form': form,
            'register': register, 'return_item': item,
        })


@never_cache
def join(request):
    return account_form(request, register=True)


@never_cache
def sign_in(request):
    return account_form(request, register=False)


@require_POST
def sign_out(request):
    logout(request)
    return redirect(reverse('home') + '?' + preferences(request)['query'])


@never_cache
def wishlist(request):
    prefs = preferences(request)
    if not request.user.is_authenticated:
        return redirect(reverse('login') + '?' + prefs['query'])
    saved = request.user.wishlist_items.filter(product__visible=True).select_related('product')
    return render(request, 'store/wishlist.html', {
        **prefs, **cart_data(request, prefs),
        'products': [card(entry.product, prefs) for entry in saved],
    })


@require_POST
def save_product(request, pk):
    prefs = preferences(request)
    suffix = '?' + prefs['query']
    if not request.user.is_authenticated:
        return redirect(reverse('login') + suffix + f'&item={pk}')
    action = request.POST.get('action')
    if action == 'save':
        product = get_object_or_404(Product, pk=pk, visible=True)
        WishlistItem.objects.get_or_create(owner=request.user, product=product)
    elif action == 'remove':
        request.user.wishlist_items.filter(product_id=pk).delete()
    else:
        return HttpResponseBadRequest('Unknown wishlist action.')
    if request.POST.get('source') == 'detail':
        return redirect(reverse('detail', args=[pk]) + suffix)
    return redirect(reverse('wishlist') + suffix)
