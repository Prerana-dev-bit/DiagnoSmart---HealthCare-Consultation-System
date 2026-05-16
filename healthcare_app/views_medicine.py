"""
Medicine-related views for the Healthcare Management System.
Includes medicine listing, cart system, and order system.
"""

import csv
import os
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings

from .models import Medicine, Cart, Order, OrderItem


# =====================================================
# IMPORT MEDICINES FROM CSV
# =====================================================

def import_medicines_from_csv(request):

    csv_file_path = os.path.join(
        settings.BASE_DIR,
        'ml_model',
        'dataset',
        'disease_medicine.csv'
    )

    imported_count = 0
    updated_count = 0
    error_count = 0

    try:
        with open(csv_file_path, 'r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)

            for row in reader:
                try:
                    generic_name = row.get('generic_name', '').strip()
                    brand_name = row.get('brand_name', '').strip()
                    description = row.get('description', '').strip()
                    price = row.get('price', '0').strip()
                    stock = row.get('stock', '0').strip()
                    image_link = row.get('image_link', '').strip()

                    if not generic_name:
                        continue

                    try:
                        price = float(price)
                    except ValueError:
                        price = 0.0

                    try:
                        stock = int(stock)
                    except ValueError:
                        stock = 0

                    medicine, created = Medicine.objects.update_or_create(
                        generic_name=generic_name,
                        brand_name=brand_name,
                        defaults={
                            'description': description,
                            'price': price,
                            'stock': stock,
                            'image_link': image_link,
                        }
                    )

                    if created:
                        imported_count += 1
                    else:
                        updated_count += 1

                except Exception:
                    error_count += 1

        messages.success(
            request,
            f"{imported_count} imported, {updated_count} updated, {error_count} errors."
        )

    except Exception as e:
        messages.error(request, f"Error importing CSV: {str(e)}")

    return redirect('medicine_list')


# =====================================================
# MEDICINE LIST
# =====================================================

def medicine_list(request):
    search_query = request.GET.get('search', '')

    if search_query:
        medicines = Medicine.objects.filter(
            generic_name__icontains=search_query
        ) | Medicine.objects.filter(
            brand_name__icontains=search_query
        )
    else:
        medicines = Medicine.objects.all()

    return render(request, 'healthcare_app/medicine_list.html', {
        'medicines': medicines,
        'search_query': search_query
    })


# =====================================================
# ADD TO CART
# =====================================================

@login_required
def add_to_cart(request, medicine_id):
    medicine = get_object_or_404(Medicine, id=medicine_id)

    if medicine.stock <= 0:
        messages.error(request, "Out of stock!")
        return redirect('medicine_list')

    cart_item, created = Cart.objects.get_or_create(
        user=request.user,
        medicine=medicine
    )

    if not created:
        if medicine.stock > cart_item.quantity:
            cart_item.quantity += 1
            cart_item.save()
        else:
            messages.warning(request, "Maximum stock reached.")
            return redirect('medicine_list')

    messages.success(request, "Added to cart successfully.")
    return redirect('medicine_list')


# =====================================================
# VIEW CART
# =====================================================

@login_required
def cart_view(request):
    cart_items = Cart.objects.filter(user=request.user)
    total = sum(item.total_price for item in cart_items)

    return render(request, 'healthcare_app/cart.html', {
        'cart_items': cart_items,
        'total': total
    })


# =====================================================
# UPDATE CART
# =====================================================

@login_required
def update_cart(request, cart_item_id):
    cart_item = get_object_or_404(
        Cart,
        id=cart_item_id,
        user=request.user
    )

    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))

        if quantity <= 0:
            cart_item.delete()
        elif quantity <= cart_item.medicine.stock:
            cart_item.quantity = quantity
            cart_item.save()
        else:
            messages.error(request, "Not enough stock.")

    return redirect('cart')


# =====================================================
# REMOVE FROM CART
# =====================================================

@login_required
def remove_from_cart(request, cart_item_id):
    cart_item = get_object_or_404(
        Cart,
        id=cart_item_id,
        user=request.user
    )
    cart_item.delete()

    messages.success(request, "Item removed.")
    return redirect('cart')


# =====================================================
# CHECKOUT
# =====================================================

@login_required
def checkout(request):
    cart_items = Cart.objects.filter(user=request.user)

    if not cart_items:
        messages.warning(request, "Cart is empty.")
        return redirect('medicine_list')

    # Calculate total price from cart items
    order_total = sum(item.total_price for item in cart_items)

    # Validate stock first
    for item in cart_items:
        if item.medicine.stock < item.quantity:
            messages.error(
                request,
                f"Not enough stock for {item.medicine.generic_name}"
            )
            return redirect('cart')

    # Create Order with total price
    order = Order.objects.create(
        user=request.user,
        total_price=order_total
    )

    for item in cart_items:
        # Create OrderItem
        OrderItem.objects.create(
            order=order,
            medicine=item.medicine,
            quantity=item.quantity,
            price=item.medicine.price
        )

        # Reduce stock
        item.medicine.stock -= item.quantity
        item.medicine.save()

    # Clear cart
    cart_items.delete()

    messages.success(request, "Order placed successfully!")
    return redirect('order_list')


# =====================================================
# ORDER LIST
# =====================================================

@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user).order_by('-order_date')
    
    # Get order items for each order
    order_items = {}
    for order in orders:
        order_items[order.id] = order.items.all()

    return render(request, 'healthcare_app/orders.html', {
        'orders': orders,
        'order_items': order_items
    })
