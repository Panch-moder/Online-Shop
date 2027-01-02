from decimal import Decimal
from types import SimpleNamespace

from django.core import paginator
from django.shortcuts import render, redirect, get_object_or_404

from .forms import ProductReviewForm, GuestCheckoutForm
from .models import Product, Cart, CartItem, Order, OrderItem, ProductReview
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import Paginator
from django.contrib import messages
from django.db import transaction
from django.http import JsonResponse, HttpResponse
from django.urls import reverse 
import mimetypes
from pathlib import Path

from django.conf import settings
from django.http import FileResponse, Http404

def serve_media(request, file_path):
    media_root = Path(settings.MEDIA_ROOT).resolve()
    full_path = (media_root / file_path).resolve()

    if not full_path.is_relative_to(media_root):
        raise Http404

    if not full_path.is_file():
        raise Http404

    content_type, _ = mimetypes.guess_type(full_path.name)

    allowed_types = {
        "image/jpeg",
        "image/png",
        "image/webp",
        "image/gif",
        "image/avif",
        "image/bmp",
    }

    if content_type not in allowed_types:
        raise Http404

    response = FileResponse(
        full_path.open("rb"),
        content_type=content_type
    )

    response["X-Content-Type-Options"] = "nosniff"

    return response


def about(request):
    return render(request, 'store/about.html', {"products": [
        {"name": "Phone", "price": "15550 ₽", "desc": "The best phone ever!", "stock": 1},
        {"name": "Tablet", "price": "25550 ₽", "desc": "The best tablet ever!", "stock": 0},
        {"name": "PC", "price": "55550 ₽", "desc": "The best PC ever! Check it out! Low price!", "stock": 0},
        {"name": "Monitor", "price": "23550 ₽", "desc": "The best screen ever!", "stock": 1}
    ]})

def products(request):
    cart_quantities = {}

    try:
        products = Product.objects.all()
        max_price = request.GET.get("max_price")
        min_price = request.GET.get("min_price")
        allowed_sort_options = {"price", "-price", "name", "-name"}
        sort = request.GET.get("sort")

        if max_price is not None and max_price.isdigit():
            max_price = int(max_price)
        elif max_price is not None:
            messages.warning(request, "Please enter a valid MAX numeric parameter")
            max_price = None

        if min_price is not None and min_price.isdigit():
            min_price = int(min_price)
        elif min_price is not None:
            messages.warning(request, "Please enter a valid MIN numeric parameter")
            min_price = None

        if max_price is not None and min_price is not None and min_price > max_price:
            messages.warning(request, "MIN price can't be greater than MAX")
        else:
            if max_price is not None:
                products = products.filter(price__lte=max_price)
            if min_price is not None:
                products = products.filter(price__gte=min_price)

        if sort in allowed_sort_options:
            products = products.order_by(sort)

    except (ValueError, TypeError):
        messages.warning(request, "Please enter a valid numeric parameter")
        products = Product.objects.all()

    #Without the "stock out"
    products = products.filter(stock__gt=0)

    if request.user.is_authenticated:
        cart_quantities = dict(
            CartItem.objects
            .filter(cart__user=request.user)
            .values_list("product_id", "quantity")
        )
    else:
        cart_quantities = {int(product_id): quantity for product_id, quantity in request.session.get("cart", {}).items()}

    for product in products:
        product.cart_quantity = cart_quantities.get(product.id, 0)

    paginator = Paginator(products, 16)
    products = paginator.get_page(request.GET.get("page"))

    query_params = request.GET.copy()
    query_params.pop("page", None)
    query_string = query_params.urlencode()

    return render(
        request,
        "store/products.html",
        {"query_string": query_string, "products": products}
    )

def product_page(request, id):
    product = get_object_or_404(Product, id=id)
    product.cart_quantity = 0
   
    images = product.productimage_set.order_by("id")
    current_image = images.first()

    product_review = None

    if request.user.is_authenticated:
        product_review = ProductReview.objects.filter(
            product=product,
            user=request.user
        ).first()

    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect("login")

        form = ProductReviewForm(
            request.POST,
            instance=product_review
        )

        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.product = product
            review.save()

            return redirect("product_page", id=product.id)
    else:
        form = ProductReviewForm(instance=product_review)

    if request.user.is_authenticated:
        product.cart_quantity = (
            CartItem.objects
            .filter(cart__user=request.user, product=product)
            .values_list("quantity", flat=True)
            .first() or 0
        )
    
    else:
        cart = request.session.get("cart", {})
        product.cart_quantity = cart.get(str(product.id), 0)        
    
    return render(request, "store/product_page.html", {
        "product": product,
        "form": form,
        "current_image": current_image,
    })

def register(request):

    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("login")
    else:
        form = UserCreationForm()
    return render(
        request, 
        'registration/registration.html', 
        {"form": form}
    )

@require_POST
def update_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    action = request.POST.get("action")

    if action not in {"add", "increase", "decrease", "set", "buy"}:
        return JsonResponse({"error": "Invalid action"}, status=400)

    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)

        cart_item = CartItem.objects.filter(
            cart=cart,
            product=product
        ).first()

        quantity = cart_item.quantity if cart_item else 0

    else:
        cart = request.session.get("cart", {})

        quantity = cart.get(str(product.id), 0)

    if action in {"add", "buy"}:
        if quantity == 0 and product.stock > 0:
            quantity = 1

    elif action == "increase":
        if quantity < product.stock:
            quantity += 1

    elif action == "decrease":
        quantity = max(0, quantity - 1)

    elif action == "set":
        try:
            quantity = int(request.POST.get("quantity", ""))
        except ValueError:
            return JsonResponse({"error": "Invalid quantity"}, status=400)

        quantity = max(0, min(quantity, product.stock))

    if request.user.is_authenticated:
        if quantity == 0:
            if cart_item:
                cart_item.delete()
        elif cart_item:
            cart_item.quantity = quantity
            cart_item.save(update_fields=["quantity"])
        else:
            CartItem.objects.create(
                cart=cart,
                product=product,
                quantity=quantity
            )
    else:
        if quantity == 0:
            cart.pop(str(product.id), None)
        else:
            cart[str(product.id)] = quantity

        request.session["cart"] = cart
    
    product.cart_quantity = quantity
    
    if action == "buy":
        response = HttpResponse()
        response["HX-Redirect"] = reverse("cart")
        return response
 
    return render(
        request, 
        'store/partials/product_cart_control.html', 
        {"product": product}
    )

def get_cart_items(request):
    print("Пользователь:", request.user, "| Авторизован:", request.user.is_authenticated)
    if request.user.is_authenticated:
        cart = request.user.cart
        return CartItem.objects.filter(cart=cart)

    cart = request.session.get("cart", {})
    products = Product.objects.filter(id__in=cart.keys())

    cart_items = []

    for product in products:
        cart_items.append(SimpleNamespace(
            product=product,
            quantity=cart[str(product.id)],
            image=product.productimage_set.first(),
        ))

    return cart_items

def cart(request):
    cart_items = get_cart_items(request)

    quantity_of_items = 0
    total = 0
    guest_checkout_form = GuestCheckoutForm()

    for item in cart_items:
        quantity_of_items += item.quantity
        item.line_total = item.product.price * item.quantity
        total += item.line_total
    discount = total * Decimal("0.10")
    final_total = total - discount

    return render(request, "store/cart.html", {
        "cart_items": cart_items,
        "quantity_of_items": quantity_of_items,
        "total": total, "discount": discount,
        "final_total": final_total,
        "guest_checkout_form": guest_checkout_form,
        "has_selected_items": False,
        "select_all": False,
    })

def cart_selection(request):
    is_select_all = request.headers.get("hx-trigger") == "select-all"
    select_all = request.GET.get("select_all") == "on"
    cart_items = get_cart_items(request)
    
    if is_select_all:
        for item in cart_items:
            item.selected = select_all
    
    else:
        selected_items = request.GET.getlist("selected_items")
        for item in cart_items:
            item.selected = str(item.product.id) in selected_items


    has_selected_items = any(item.selected for item in cart_items)
    select_all = bool(cart_items) and all(item.selected for item in cart_items)

    return render(
        request, 
        "store/partials/cart_selection.html", {
        "cart_items": cart_items, 
        "select_all": select_all, 
        "has_selected_items": has_selected_items,
        "update_delete_button": True
        }
    )

@require_POST
def delete_selected_from_cart(request):
    selected_items = request.POST.getlist("selected_items")
    
    if request.user.is_authenticated:
        cart = request.user.cart
        CartItem.objects.filter(product_id__in=selected_items, cart=cart).delete()
    
    else:
        cart = request.session["cart"]
        for selected_item in selected_items:
            cart.pop(selected_item, None)
        request.session.modified = True

    cart_items = get_cart_items(request)

    return render(
        request, 
        "store/partials/cart_selection.html", {
        "cart_items": cart_items, 
        "select_all": False,
        "has_selected_items": False,
        "update_delete_button": True
        }
    )

@require_POST
def checkout(request):

    if request.user.is_authenticated:
        cart = request.user.cart
        cart_items = CartItem.objects.filter(cart=cart)
        order = Order(user=request.user)
    else:
        cart = request.session.get("cart", {})
        products = Product.objects.filter(id__in=cart.keys())

        cart_items = []

        for product in products:
            cart_items.append(SimpleNamespace(product=product, quantity=cart[str(product.id)]))

        form = GuestCheckoutForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = None
        else:
            return render(request, "store/cart.html", {"cart_items": cart_items, "guest_checkout_form": form})

    has_stock_issues = False
    issue_items_list = []

    if not cart_items:
        return redirect("cart")

    with transaction.atomic():

        for item in cart_items:
            if item.quantity > item.product.stock:
                has_stock_issues = True
                issue_items_list.append(
                    {"name": item.product.name,
                     "quantity": item.quantity,
                     "stock": item.product.stock}
                )

        if has_stock_issues:
            for item in issue_items_list:
                messages.warning(
                    request,
                    message=(
                        f"We have only {item['stock']} {item['name']} in stock, "
                        f"but you've selected {item['quantity']}. "
                        f"Please reduce the quantity to continue."
                    )
                )
            return redirect("cart")

        order.save()

        for item in cart_items:
            OrderItem.objects.create(
                order=order, product=item.product,
                product_name=item.product.name, price=item.product.price,
                quantity=item.quantity
            )
            item.product.stock -= item.quantity
            item.product.save()
        if request.user.is_authenticated:
            cart_items.delete()
        else:
            request.session["cart"] = {}

        messages.success(request, message=f"Order {order.id} has been placed successfully!")
    return redirect("cart")

def product_gallery (request, product_id, image_id, direction):
    product = get_object_or_404(Product, id=product_id)
    images = product.productimage_set.order_by("id")
    current_image = get_object_or_404(images, id=image_id)
    
    if direction == "next":
        next_image = images.filter(id__gt=current_image.id).first()

        if next_image is None:
            next_image = images.first()

    elif direction == "previous":
        next_image = images.filter(id__lt=current_image.id).last()

        if next_image is None:
            next_image = images.last()

    else:
        raise Http404("Invalid gallery direction")

    return render(
        request, "store/partials/product_page_gallery.html", {
        "product": product,
        "current_image": next_image,
    })

def user(request):
    if request.user.is_authenticated:
        user = request.user
        total = 0
        orders = Order.objects.filter(user=user)
        username = request.user.get_username()
        return render(request, "store/user.html", {"username": username, "orders": orders})
    else:
        #show register page
        return redirect("register")

