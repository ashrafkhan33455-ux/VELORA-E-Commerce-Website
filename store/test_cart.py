from django.test import TestCase, Client
from django.urls import reverse
from .models import Product


class CartTests(TestCase):
    def setUp(self):
        self.item = Product.objects.get(name="Belted camel coat")
        self.url = reverse("change-cart", args=[self.item.pk])

    def add(self, size, qty):
        return self.client.post(self.url, {"action": "add", "size": size, "quantity": qty})

    def test_size_price_and_visibility(self):
        self.add('M', 2)
        self.add('S', 1)
        self.add('M', 1)
        page = self.client.get('/cart/')
        self.assertEqual(len(page.context["lines"]), 2)
        self.assertContains(page, 'USD $996')
        self.assertContains(self.client.get('/cart/?lang=zh&currency=CNY'), 'CNY ¥7,196')
        self.assertEqual(Client().get('/cart/').context['count'], 0)
        self.item.usd = '49.99'
        self.item.save()
        self.assertContains(self.client.get('/cart/'), 'USD $199.96')
        self.item.visible = False
        self.item.save()
        self.assertEqual(self.client.get('/cart/').context['count'], 0)
        self.assertEqual(self.add('S', 1).status_code, 404)
        self.assertEqual(self.client.get(reverse("detail", args=[self.item.pk])).status_code, 404)

    def test_validation_and_removal(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)
        self.assertEqual(Client(enforce_csrf_checks=True).post(self.url).status_code, 403)
        for args in [('S',0),('M',11),('L','abc'),('fake',1)]:
            self.assertEqual(self.add(*args).status_code, 400)
        self.add('S',10)
        self.add('S',1)
        self.assertEqual(self.client.get('/cart/').context['count'], 10)
        for action, count in [('minus',9),('plus',10),('remove',0)]:
            self.client.post(self.url, {"action": action, "size": "S"})
            self.assertEqual(self.client.get('/cart/').context['count'], count)
