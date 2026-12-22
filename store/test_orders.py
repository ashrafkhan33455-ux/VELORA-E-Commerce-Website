from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from django.urls import reverse

from .models import Order, Product


class CheckoutTest(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user('customer')
        self.client.force_login(self.user)
        self.item = Product.objects.get(name="Belted camel coat")
        self.client.post(reverse("change-cart", args=[self.item.id]),
                         dict(action="add", size="L", quantity=2))
        self.path = '/checkout/?currency=CNY'
        self.data = dict(key=self.client.get(self.path).context['key'],
                         destination='campus', payment='approve', total='0.01')

    def test_decline_then_approve(self):
        r = self.client.post(self.path, dict(self.data, payment='decline'))
        self.assertContains(r, 'declined')
        self.assertFalse(Order.objects.exists())
        self.assertEqual(self.client.get('/cart/').context['count'], 2)
        response = self.client.post(self.path, self.data)
        order = Order.objects.get()
        self.assertEqual(order.total, Decimal('3598.00'))
        self.assertEqual(order.lines.get().size, 'L')
        self.assertEqual(self.client.get('/cart/').context['count'], 0)
        self.client.post(self.path, self.data)
        self.assertEqual(Order.objects.count(), 1)
        self.item.delete()
        self.assertContains(self.client.get(response.url), 'Belted camel coat')
        self.assertContains(self.client.get('/orders/'), '¥3,598')
        self.client.force_login(get_user_model().objects.create_user('someoneelse'))
        self.assertEqual(self.client.get(response.url).status_code, 404)
        self.assertNotContains(self.client.get('/orders/'), str(order))

    def test_fresh_review(self):
        self.assertEqual(Client().get(self.path).status_code, 302)
        self.client.post(self.path, dict(self.data, key='bad'))
        self.item.cny = 1700
        self.item.save()
        self.assertContains(self.client.post(self.path, self.data), 'order changed')
        self.assertFalse(Order.objects.exists())

    def test_update_in_admin(self):
        self.client.post(self.path, self.data)
        order = Order.objects.get()
        staff = Client()
        staff.force_login(get_user_model().objects.create_superuser('staff'))
        url = reverse('admin:store_order_change', args=[order.pk])
        self.assertContains(staff.get(url), 'Belted camel coat')
        self.assertEqual(staff.post(url, {
            'status': 'shipped', '_save':'Save',
            'lines-TOTAL_FORMS':'1', 'lines-INITIAL_FORMS':'1',
            'lines-0-id': order.lines.get().pk, 'lines-0-order':order.pk
        }).status_code,302)
        self.assertContains(self.client.get('/orders/'), 'Shipped')
        self.assertContains(self.client.get('/orders/?lang=zh'), '已发货')
