"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from store.views import (
        home, products, product_page, register, update_cart, 
        cart, checkout, show_orders, serve_media, product_gallery,
        cart_selection, delete_selected_from_cart,
)
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('admin/', admin.site.urls),
    path('media/<path:file_path>', serve_media, name='serve_media'),
    path('', home, name='home'),
    path('products/', products, name='products'),
    path('products/<int:id>', product_page, name='product_page'),
    path('products/<int:product_id>/gallery/<int:image_id>/<str:direction>',
        product_gallery,
        name='product_gallery'
        ),
    path('accounts/', include('django.contrib.auth.urls')),
    path('accounts/register', register, name='register'),
    path('cart/update/<int:product_id>', update_cart, name='update_cart'),
    path('cart/', cart, name='cart'),
    path('cart/selection/', cart_selection, name='cart_selection'),
    path('cart/delete_item/', delete_selected_from_cart, name='delete_selected_from_cart'),
    path('cart/checkout', checkout, name='checkout'),
    path('accounts/my-orders', show_orders, name='show_orders'),
]

