"""Simulated checkout, customer history and manually updated delivery progress."""
import uuid
from decimal import Decimal

from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from .models import Order, OrderLine, Product
from .views import preferences, cart_data, money


def route(name, prefs, *args):
    return reverse(name, args=args) + '?' + prefs['query']


def order_info(order, zh):
    names = ['已下单', '配货中', '已发货', '已送达'] if zh else [s[1] for s in Order.STAGES]
    index = [s[0] for s in Order.STAGES].index(order.status)
    currency = {'yuan': order.currency == 'CNY'}
    items = []
    for line in order.lines.all():
        items.append({'name': line.name_zh if zh else line.name,
                      'size': line.size, 'quantity': line.quantity,
                      'amount': money(line.quantity * line.unit_price, currency)})
    places = {'city': '市区公寓', 'campus': '校园宿舍'}
    return {'record': order, 'total': money(order.total, currency),
            'stage': names[index], 'index': index, 'steps': names, 'items': items,
            'destination': places[order.destination] if zh else order.get_destination_display()}


@never_cache
def history(request):
    prefs = preferences(request)
    if not request.user.is_authenticated:
        return redirect(route('login', prefs) + '&item=orders')
    orders = Order.objects.filter(owner=request.user).prefetch_related('lines')
    return render(request, 'store/orders.html', {
        **prefs, **cart_data(request, prefs),
        'orders': [order_info(row, prefs['zh']) for row in orders]})


@never_cache
def track(request, pk):
    prefs = preferences(request)
    if not request.user.is_authenticated:
        return redirect(route('login', prefs) + '&item=orders')
    order = get_object_or_404(Order, pk=pk, owner=request.user)
    return render(request, 'store/track.html', {
        **prefs, **cart_data(request, prefs), 'info': order_info(order, prefs['zh'])})


@never_cache
@require_http_methods(['GET', 'POST'])
def checkout(request):
    prefs = preferences(request)
    zh, yuan = prefs['zh'], prefs['yuan']
    if not request.user.is_authenticated:
        return redirect(route('login', prefs) + '&item=checkout')
    cart = cart_data(request, prefs)
    if not cart['lines']:
        return redirect(route('cart', prefs))
    currency = 'CNY' if yuan else 'USD'
    # A fresh review is required if quantities, currency or prices change.
    summary = [currency, [[line[k] for k in ('id', 'size', 'quantity', 'price')]
                          for line in cart['lines']]]
    current = request.session.get('review', {})
    error = ''
    place = request.POST.get('destination', 'city')
    if request.method == 'POST':
        result = request.POST.get('payment')
        if (not current.get('key') or current['key'] != request.POST.get('key')
                or current.get('summary') != summary):
            error = '订单内容已更新，请重新确认。' if zh else 'The order changed. Review the current items and prices before trying again.'
        elif place not in ('city', 'campus') or result not in ('approve', 'decline'):
            error = '请选择地址和支付结果。' if zh else 'Choose a demo address and a payment outcome.'
        elif result == 'decline':
            error = '模拟付款失败。未创建订单，请重试。' if zh else 'Demo payment declined. No order was created. You can try again.'
        else:
            with transaction.atomic():
                products = Product.objects.select_for_update().filter(visible=True).in_bulk(
                    [row['id'] for row in cart['lines']])
                lines = []
                total = Decimal('0')
                for row in cart['lines']:
                    item = products.get(row['id'])
                    if not item or money(item.cny if yuan else item.usd, prefs) != row['price']:
                        return redirect(route('checkout', prefs))
                    price = item.cny if yuan else item.usd
                    total += price * row['quantity']
                    lines.append(OrderLine(name=item.name, name_zh=item.name_zh, size=row['size'],
                                           quantity=row['quantity'], unit_price=price))
                order, created = Order.objects.get_or_create(
                    owner=request.user, reference=current['key'],
                    defaults=dict(currency=currency, total=total, destination=place))
                if created:
                    for line in lines:
                        line.order = order
                    OrderLine.objects.bulk_create(lines)
            request.session.pop('bag', None)
            request.session.pop('review', None)
            messages.success(request, '模拟付款成功。未实际扣款。' if zh else
                             'Demo payment approved. No money was charged.', extra_tags='bag')
            return redirect(route('track', prefs, order.pk))
    if current.get('summary') != summary or not current.get('key'):
        current = {'key': str(uuid.uuid4()), 'summary': summary}
        request.session['review'] = current
    return render(request, 'store/checkout.html', {
        **prefs, **cart, 'key': current['key'], 'place': place, 'error': error})
