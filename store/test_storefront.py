from django.test import TestCase
from .models import Product


class StorefrontTests(TestCase):
    def test_bilingual_collection_links(self):
        home = self.client.get("/", {"lang": "zh", "currency": "CNY"})
        self.assertContains(home, 'class="spread ', count=3)
        for style, title in Product.STYLE_ZH.items():
            self.assertContains(home, f'currency=CNY&amp;style={style}"')
            page = self.client.get("/", {"style": style, "lang": "zh", "currency": "CNY"})
            self.assertContains(page, title)
            self.assertContains(page, "¥")
            self.assertContains(page, "<article ", count=2)
            self.assertTrue(all(p["style"] == style for p in page.context["products"]))

    def test_department_links(self):
        for department in ("men", "women"):
            page = self.client.get("/", {"group": department})
            self.assertContains(page, "<article ", count=4)
            self.assertTrue(all(p["audience"] == department for p in page.context["products"]))
