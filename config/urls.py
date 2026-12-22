from django.contrib import admin
from django.urls import path
from store.views import home, detail, cart, change_cart
from store import accounts, orders

urlpatterns = [
    path("checkout/", orders.checkout, name="checkout"),
    path("orders/", orders.history, name="orders"),
    path("orders/<int:pk>/", orders.track, name="track"),
    path("register/", accounts.join, name="register"),
    path("login/", accounts.sign_in, name="login"),
    path("logout/", accounts.sign_out, name="logout"),
    path("wishlist/", accounts.wishlist, name="wishlist"),
    path("wishlist/<int:pk>/", accounts.save_product, name="save-product"),
    path('', home, name='home'),
    path("product/<int:pk>/", detail, name="detail"),
    path("cart/", cart, name="cart"),
    path("cart/<int:pk>/", change_cart, name="change-cart"),
    path('admin/', admin.site.urls),
]

from django.conf import settings
from django.conf.urls.static import static

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
