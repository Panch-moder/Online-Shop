from django import forms
from .models import ProductReview, Order


class ProductReviewForm(forms.ModelForm):
    class Meta:
        model = ProductReview
        fields = ["review", "rate"]

class GuestCheckoutForm(forms.ModelForm):
    customer_name = forms.CharField(required=True)
    customer_email = forms.EmailField(required=True)
    customer_phone = forms.CharField(required=True)

    class Meta:
        model = Order
        fields = ["customer_name", "customer_email", "customer_phone"]