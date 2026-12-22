from django.test import TestCase
from django.contrib.staticfiles import finders
from html.parser import HTMLParser

class Photos(HTMLParser):
    def handle_starttag(self, tag, attrs):
        if tag == 'img':
            path = dict(attrs)['src'].removeprefix('/static/')
            assert finders.find(path), path

class CatalogTests(TestCase):
    def test_homepage(self):
        for lang, name in [('en','Belted camel coat'), ('zh','驼色系带大衣')]:
            for currency, price in [('USD', '$249'), ('CNY', '¥1,799')]:
                response = self.client.get('/', {'lang':lang, 'currency':currency})
                self.assertContains(response, name)
                self.assertContains(response, price)
                self.assertContains(response, '<article ', count=8)
                Photos().feed(response.content.decode())


from io import BytesIO
from tempfile import TemporaryDirectory

from PIL import Image
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from .models import Product


class CatalogAdminTests(TestCase):
    def setUp(self):
        self.admin = get_user_model().objects.create_superuser('testadmin')
        self.data = dict(name='Denim jacket', name_zh='牛仔夹克', department='men',
                         style='Premium', usd='89.95', cny='650', visible='on', _save='Save')

    def test_admin_edit_visibility_and_delete(self):
        product = Product.objects.get(name='Belted camel coat')
        change = reverse('admin:store_product_change', args=[product.pk])
        self.assertEqual(self.client.get(change).status_code, 302)
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(change).status_code, 200)
        self.assertEqual(self.client.post(change, self.data).status_code, 302)
        self.assertContains(self.client.get('/'), '$89.95')
        self.assertContains(self.client.get('/?lang=zh&currency=CNY'), '牛仔夹克')
        self.assertContains(self.client.get('/?lang=zh&currency=CNY'), '¥650')
        self.data.pop('visible')
        self.assertEqual(self.client.post(change, self.data).status_code, 302)
        self.assertNotContains(self.client.get('/'), 'Denim jacket')
        self.assertEqual(self.client.post(reverse('admin:store_product_delete', args=[product.pk]),
                                          {'post': 'yes'}).status_code, 302)
        self.assertFalse(Product.objects.filter(pk=product.pk).exists())

    def test_photo_and_add(self):
        self.client.force_login(self.admin)
        url = reverse('admin:store_product_add')
        self.assertContains(self.client.post(url, self.data), 'Please choose a product photo.')
        with TemporaryDirectory() as temp, self.settings(MEDIA_ROOT=temp):
            stream = BytesIO()
            Image.new('RGB', (8,8), 'blue').save(stream, format='PNG')
            self.data['photo'] = SimpleUploadedFile('blue.png', stream.getvalue(), content_type='image/png')
            self.assertEqual(self.client.post(url, self.data).status_code, 302)
            item = Product.objects.get(name='Denim jacket')
            self.assertContains(self.client.get('/'), item.photo.url)
            self.assertTrue(item.photo.storage.exists(item.photo.name))
