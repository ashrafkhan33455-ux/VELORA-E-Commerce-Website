from uuid import uuid4

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from .models import Product, WishlistItem


class MemberTests(TestCase):
    def setUp(self):
        self.item = Product.objects.first()
        self.url = reverse('save-product', args=[self.item.pk])
        self.secret = uuid4().hex

    def register(self):
        return self.client.post('/register/', {
            'username': 'shopper', 'password1': self.secret, 'password2': self.secret,
        })

    def test_registration_and_cart(self):
        self.client.post(reverse('change-cart', args=[self.item.pk]),
                         {'size':'S', 'action':'add', 'quantity':2})
        self.assertEqual(self.register().status_code, 302)
        user = get_user_model().objects.get(username='shopper')
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertTrue(user.check_password(self.secret))
        self.assertEqual(self.client.get('/cart/').context['count'], 2)
        self.client.post(self.url, {'action':'save'})
        self.client.post('/logout/')
        self.assertEqual(self.client.get('/cart/').context['count'], 0)
        self.assertEqual(self.client.get('/wishlist/').status_code, 302)
        self.client.post('/login/', {'username':'shopper', 'password':self.secret})
        self.assertContains(self.client.get('/wishlist/'), self.item.name)

    def test_private_and_idempotent(self):
        self.assertEqual(self.client.post(self.url, {'action':'save'}).status_code, 302)
        self.assertFalse(WishlistItem.objects.exists())
        one = get_user_model().objects.create_user(username='one')
        two = get_user_model().objects.create_user(username='two')
        self.client.force_login(one)
        for _ in range(2):
            self.client.post(self.url, {'action':'save'})
        self.assertEqual(one.wishlist_items.count(), 1)
        self.client.force_login(two)
        self.assertNotContains(self.client.get('/wishlist/'), self.item.name)
        self.client.post(self.url, {'action':'remove','owner':one.pk})
        self.assertEqual(one.wishlist_items.count(), 1)
        self.client.force_login(one)
        self.item.visible=False
        self.item.save()
        self.assertNotContains(self.client.get('/wishlist/'), self.item.name)
        self.assertEqual(self.client.post(self.url, {'action':'save'}).status_code, 404)

    def test_forms(self):
        self.assertEqual(self.client.get('/logout/').status_code, 405)
        self.assertEqual(self.client.get(self.url).status_code, 405)
        self.assertEqual(Client(enforce_csrf_checks=True).post('/register/').status_code,403)
        self.assertContains(self.client.get('/register/?lang=zh'), '创建账户')
        self.client.post('/register/', {'username':'x', 'password1':'123', 'password2':'123'})
        self.assertFalse(get_user_model().objects.filter(username='x').exists())
