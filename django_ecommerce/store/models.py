# store/models.py
from django.db import models
from django.contrib.auth.models import User
# Imports needed for signals
from django.db.models.signals import post_save
from django.dispatch import receiver

class Product(models.Model):
    name = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    digital = models.BooleanField(default=False, null=True, blank=True) # Is it a digital product?
    image = models.ImageField(null=True, blank=True)
    description = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.name

    @property
    def imageURL(self):
        # Prevents errors if no image is uploaded
        try:
            url = self.image.url
        except:
            url = ''
        return url

class Order(models.Model):
    # Link to a registered user (optional, can be null for guest checkout later)
    # Note: Linking directly to User model here, fitting the adjusted views.py
    customer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    date_ordered = models.DateTimeField(auto_now_add=True)
    complete = models.BooleanField(default=False) # False = 'Cart', True = 'Placed Order'
    transaction_id = models.CharField(max_length=100, null=True)

    def __str__(self):
        return str(self.id)

    @property
    def get_cart_total(self):
        orderitems = self.orderitem_set.all()
        total = sum([item.get_total for item in orderitems])
        return total

    @property
    def get_cart_items(self):
        orderitems = self.orderitem_set.all()
        total = sum([item.quantity for item in orderitems])
        return total

class OrderItem(models.Model):
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    order = models.ForeignKey(Order, on_delete=models.SET_NULL, null=True)
    quantity = models.IntegerField(default=0, null=True, blank=True)
    date_added = models.DateTimeField(auto_now_add=True)

    @property
    def get_total(self):
        return self.product.price * self.quantity

# Simple shipping model for physical goods
class ShippingAddress(models.Model):
    customer = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    order = models.ForeignKey(Order, on_delete=models.SET_NULL, null=True)
    address = models.CharField(max_length=200, null=False)
    city = models.CharField(max_length=200, null=False)
    state = models.CharField(max_length=200, null=False)
    zipcode = models.CharField(max_length=200, null=False)
    date_added = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.address

# Signals configuration
# This listener is triggered whenever a User is saved.
@receiver(post_save, sender=User)
def create_customer(sender, instance, created, **kwargs):
    if created:
        # In this current simple setup, the User acts as the Customer directly in views.py.
        # If you decide later to have a separate 'Customer' model that extends User information,
        # you would instantiate that Customer model here.
        # For now, this pass is okay as views.py uses request.user directly.
        pass