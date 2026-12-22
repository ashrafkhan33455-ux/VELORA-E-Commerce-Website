from django.test import TestCase
from django.urls import reverse

from .models import Product


class DiscoveryTest(TestCase):
    def search(self, **params):
        return self.client.get('/', params).context['products']

    def test_names_and_filters(self):
        self.assertEqual(len(self.search(q='BLACK jacket')), 2)
        self.assertEqual(len(self.search(q='夹克')), 3)
        self.assertEqual(len(self.search(q='男装夹克', style='Premium')), 1)
        self.assertEqual(len(self.search(q='men', group='women')), 0)
        self.assertEqual(self.search(q='biker', lang='zh')[0]['name'], '黑色机车夹克')
        self.assertContains(self.client.get('/',{'q':'unknown999'}),'No matches')

    def test_numeric_price_sort(self):
        jacket = Product.objects.get(name='Black biker jacket')
        jacket.cny = '29.50'
        jacket.save()
        self.assertEqual(self.search(q='black jacket', sort='low', currency='CNY')[0]['id'],jacket.pk)
        self.assertEqual(self.search(q='black jacket', sort='high', currency='USD')[0]['id'],jacket.pk)

    def test_dynamic_recommendations(self):
        item = Product.objects.get(name='Black biker jacket')
        url = reverse('detail', args=[item.pk])
        item.pk = None
        item.name = 'Black biker jacket edition'
        item.save()
        self.assertEqual(self.client.get(url).context['related'][0]['id'], item.pk)
        item.visible = False
        item.save()
        self.assertFalse(self.search(q='edition'))
        cards = self.client.get(url).context['related']
        self.assertEqual(len(cards), 3)
        self.assertNotIn(item.pk,[c['id'] for c in cards])
        self.assertNotIn('Black biker jacket',[c['name'] for c in cards])
