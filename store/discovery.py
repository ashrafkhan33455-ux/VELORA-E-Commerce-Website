"""Small-catalog bilingual search and content-based product suggestions."""
import re
import unicodedata
from urllib.parse import urlencode

from .models import Product


def controls(params):
    group = params.get("group", "")
    style = params.get("style", "")
    sort = params.get("sort", "")
    return {
        "q": params.get("q", "").strip()[:100],
        "group": group if group in dict(Product.DEPARTMENTS) else "",
        "style": style if style in dict(Product.STYLES) else "",
        "sort": sort if sort in ("low", "high") else "",
    }


def query_suffix(filters):
    values = {k: v for k, v in filters.items() if v}
    return "&" + urlencode(values) if values else ""


def normalize(text):
    return unicodedata.normalize("NFKC", text).casefold().replace("’", "'")


def matches(item, terms):
    words = normalize(" ".join((item.name, item.name_zh, item.style,
                               Product.STYLE_ZH[item.style])))
    for term in terms:
        for prefix, department in (("女装", "women"), ("男装", "men")):
            if term.startswith(prefix):
                if item.department != department:
                    return False
                term = term[len(prefix):]
                break
        if term in ("women", "women's", "womens", "men", "men's", "mens"):
            if not term.startswith(item.department):
                return False
        elif term not in words:
            return False
    return True


def search(filters, yuan):
    items = Product.objects.filter(visible=True)
    if filters["group"]:
        items = items.filter(department=filters["group"])
    if filters["style"]:
        items = items.filter(style=filters["style"])
    if filters["sort"]:
        price = "cny" if yuan else "usd"
        items = items.order_by(("-" if filters["sort"] == "high" else "") + price, "pk")
    terms = normalize(filters["q"]).split()
    return [item for item in items if matches(item, terms)]


def recommend(item, yuan, limit=3):
    """Rank visible alternatives by product features. No customer data needed."""
    price = item.cny if yuan else item.usd
    def tokens(product):
        return set(re.findall(r"[a-z0-9]+", normalize(product.name)))
    source = tokens(item)
    def score(candidate):
        other = tokens(candidate)
        overlap = len(source & other) / max(len(source | other), 1)
        cost = candidate.cny if yuan else candidate.usd
        closeness = float(min(price, cost) / max(price, cost, 1))
        points = (4 * (candidate.department == item.department)
                  + 3 * (candidate.style == item.style)
                  + 3 * overlap + closeness)
        return (-points, candidate.pk)
    alternatives = Product.objects.filter(visible=True).exclude(pk=item.pk)
    return sorted(alternatives, key=score)[:limit]
