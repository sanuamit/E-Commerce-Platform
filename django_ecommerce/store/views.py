# store/views.py
from django.shortcuts import render
from .models import *
from django.http import JsonResponse
import json

def store(request):
    # Basic logic for authenticated users vs guest
    if request.user.is_authenticated:
        # REVISED: Use request.user directly as the customer
        customer = request.user
        # Get or create an incomplete order for the current user
        order, created = Order.objects.get_or_create(customer=customer, complete=False)
        # Get total cart items count for the navbar icon
        cartItems = order.get_cart_items
    else:
        # Guest logic placeholder (Create empty cart structure for now)
        order = {'get_cart_total':0, 'get_cart_items':0}
        cartItems = order['get_cart_items']

    products = Product.objects.all()
    context = {'products':products, 'cartItems':cartItems}
    return render(request, 'store/store.html', context)

def cart(request):
    if request.user.is_authenticated:
        # REVISED: Use request.user directly
        customer = request.user
        order, created = Order.objects.get_or_create(customer=customer, complete=False)
        # Get all items associated with this order
        items = order.orderitem_set.all()
        cartItems = order.get_cart_items
    else:
        # Guest cart placeholder
        items = []
        order = {'get_cart_total':0, 'get_cart_items':0}
        cartItems = order['get_cart_items']

    context = {'items':items, 'order':order, 'cartItems':cartItems}
    return render(request, 'store/cart.html', context)

def checkout(request):
    if request.user.is_authenticated:
        # REVISED: Use request.user directly
        customer = request.user
        order, created = Order.objects.get_or_create(customer=customer, complete=False)
        items = order.orderitem_set.all()
        cartItems = order.get_cart_items
    else:
        # Guest checkout placeholder
        items = []
        order = {'get_cart_total':0, 'get_cart_items':0}
        cartItems = order['get_cart_items']

    context = {'items':items, 'order':order, 'cartItems':cartItems}
    return render(request, 'store/checkout.html', context)

def updateItem(request):
    # Parse data sent from JavaScript fetch call
    data = json.loads(request.body)
    productId = data['productId']
    action = data['action']

    # FIXED: Changed JS 'console.log' to Python 'print' for server-side debugging
    print('Action:', action)
    print('Product:', productId)

    # REVISED: Use request.user directly
    customer = request.user
    product = Product.objects.get(id=productId)

    # Get or create incomplete order for current user
    order, created = Order.objects.get_or_create(customer=customer, complete=False)

    # Get or create order item connecting order and product
    orderItem, created = OrderItem.objects.get_or_create(order=order, product=product)

    # Update quantity based on action
    if action == 'add':
        orderItem.quantity = (orderItem.quantity + 1)
    elif action == 'remove':
        orderItem.quantity = (orderItem.quantity - 1)

    orderItem.save()

    # Remove item if quantity is zero or less
    if orderItem.quantity <= 0:
        orderItem.delete()

    return JsonResponse('Item was updated', safe=False)