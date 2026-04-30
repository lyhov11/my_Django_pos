from django.db import models
from django.contrib.auth.models import User
from decimal import Decimal

class Product(models.Model):
    CATEGORY_CHOICES = [
        ('food', 'អាហារ និងភេសជ្ជៈ'),
        ('electronics', 'អេឡិចត្រូនិក'),
        ('clothing', 'សម្លៀកបំពាក់'),
        ('household', 'គ្រឿងសង្ហារឹម'),
        ('other', 'ផ្សេងៗ'),
    ]

    name = models.CharField(max_length=200)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    stock = models.IntegerField(default=0)
    barcode = models.CharField(max_length=50, unique=True, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    image = models.ImageField(upload_to='products/', null=True, blank=True)

    def __str__(self):
        return f"{self.name} — ${self.price} (ស្តុក: {self.stock})"

    class Meta:
        ordering = ['name']

class Order(models.Model):
    STATUS_CHOICES = [
        ('open', 'បានបើក'),
        ('paid', 'បានបង់'),
        ('refunded', 'បានសង'),
        ('cancelled', 'បានលុបចោល'),
    ]

    cashier = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='orders',
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    created_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    @property
    def subtotal(self):
        """Calculates the price before discount"""
        return sum(item.subtotal for item in self.items.all())

    @property
    def total(self):
        """Calculates the final price: Subtotal - Discount, or 0 if cancelled"""
        # If cancelled, the order value is zero
        if self.status == 'cancelled':
            return Decimal('0.00')
            
        # Subtotal minus discount, ensuring it never goes below zero
        return max(Decimal('0.00'), self.subtotal - self.discount)

    def __str__(self):
        return f"ការបញ្ជាទិញ #{self.pk} [{self.status.upper()}] — ${self.total:.2f}"

    class Meta:
        ordering = ['-created_at']

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=8, decimal_places=2)

    @property
    def subtotal(self):
        return self.unit_price * self.quantity

    def __str__(self):
        return f"{self.quantity} × {self.product.name} @ ${self.unit_price}"