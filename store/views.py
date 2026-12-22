from decimal import Decimal
from urllib.parse import urlencode

from django.contrib import messages
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.templatetags.static import static
from django.urls import reverse
from django.views.decorators.http import require_POST

from .models import Product
from .discovery import controls, query_suffix, recommend, search

SIZES = ("XS", "S", "M", "L", "XL", "XXL")
LIMIT = 10


def preferences(request):
    zh = request.GET.get("lang") == "zh"
    yuan = request.GET.get("currency") == "CNY"
    query = urlencode({"lang": "zh" if zh else "en", "currency": "CNY" if yuan else "USD"})
    return {"zh": zh, "yuan": yuan, "query": query}


def money(amount, prefs):
    return ("¥" if prefs["yuan"] else "$") + f"{amount:,.2f}".removesuffix(".00")


def card(item, prefs):
    zh = prefs["zh"]
    return {
        "id": item.pk, "audience": item.department, "style": item.style,
        "department": ({"men": "男装", "women": "女装"}[item.department]
                       if zh else item.get_department_display()),
        "label": Product.STYLE_ZH[item.style] if zh else item.style,
        "name": item.name_zh if zh else item.name,
        "price": money(item.cny if prefs["yuan"] else item.usd, prefs),
        "photo": item.photo.url if item.photo else static(item.sample_photo),
    }


def cart_data(request, prefs):
    # Store only the product, size and count. Re-read current prices on each page.
    bag = request.session.get("bag", {})
    ids = {int(key.split(":")[0]) for key in bag}
    products = Product.objects.filter(visible=True).in_bulk(ids)
    items, valid, total = [], {}, Decimal("0")
    for key, quantity in bag.items():
        pk, size = key.split(":")
        item = products.get(int(pk))
        if item is None or size not in SIZES:
            continue
        valid[key] = quantity
        cost = quantity * (item.cny if prefs["yuan"] else item.usd)
        total += cost
        items.append({**card(item, prefs), "size": size, "quantity": quantity,
                      "line_total": money(cost, prefs)})
    if valid != bag:
        request.session["bag"] = valid
        messages.info(request, "已移除下架商品。" if prefs["zh"] else "Unavailable items were removed.", extra_tags="bag")
    return {"lines": items, "count": sum(valid.values()), "total": money(total, prefs),
            "limit": LIMIT}


def home(request):
    prefs = preferences(request)
    filters = controls(request.GET)
    products = [card(item, prefs) for item in search(filters, prefs["yuan"])]
    suffix = query_suffix(filters)
    labels = {style: Product.STYLE_ZH[style] if prefs["zh"] else style
              for style, _ in Product.STYLES}
    return render(request, "store/home.html", {
        **prefs, **cart_data(request, prefs), "products": products,
        "styles": labels, "filters": filters, "suffix": suffix,
        "searching": bool(suffix) or request.GET.get("find") == "1",
    })


def detail(request, pk):
    prefs = preferences(request)
    item = get_object_or_404(Product, pk=pk, visible=True)
    similar = recommend(item, prefs["yuan"])
    return render(request, "store/detail.html", {
        **prefs, **cart_data(request, prefs), "item": card(item, prefs),
        "suffix": query_suffix(controls(request.GET)),
        "saved": request.user.is_authenticated and request.user.wishlist_items.filter(product=item).exists(),
        "sizes": SIZES, "related": [card(p, prefs) for p in similar],
    })


def cart(request):
    prefs = preferences(request)
    return render(request, "store/cart.html", {**prefs, **cart_data(request, prefs)})


@require_POST
def change_cart(request, pk):
    prefs = preferences(request)
    size = request.POST.get("size")
    action = request.POST.get("action")
    if size not in SIZES or action not in ("add", "plus", "minus", "remove"):
        return HttpResponseBadRequest("Invalid size or action.")
    key = f"{pk}:{size}"
    bag = request.session.get("bag", {}).copy()
    old = bag.get(key, 0)
    if action == "add":
        get_object_or_404(Product, pk=pk, visible=True)
        try:
            amount = int(request.POST.get("quantity", "1"))
        except ValueError:
            return HttpResponseBadRequest("Invalid quantity.")
        if not 1 <= amount <= LIMIT:
            return HttpResponseBadRequest("Invalid quantity.")
        updated = old + amount
    elif old:
        updated = 0 if action == "remove" else old + (1 if action == "plus" else -1)
    else:
        updated = 0
    if updated > LIMIT:
        messages.info(request, "每个尺码限购10件，购物车未更改。" if prefs["zh"]
                      else "Limit of 10 per size. Your cart was unchanged.", extra_tags="bag")
    elif updated > 0:
        bag[key] = updated
    else:
        bag.pop(key, None)
    request.session["bag"] = bag
    return redirect(reverse("cart") + "?" + prefs["query"])
