"""
Custom context processors for the Healthcare app.
"""
from .models import Cart

def cart_count(request):
    """
    Add cart count to all templates for authenticated users.
    """
    if request.user.is_authenticated:
        cart_items = Cart.objects.filter(user=request.user)
        cart_count = sum(item.quantity for item in cart_items)
        return {'cart_count': cart_count}
    return {'cart_count': 0}
