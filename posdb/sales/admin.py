from django.contrib import admin
from .models import Product, Order, OrderItem

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    # If 'category', 'price', etc. are still causing red errors in the terminal,
    # comment these lines out. If they are in your models.py, they are fine!
    list_display  = ['name', 'category', 'price', 'stock', 'is_active']
    list_filter   = ['category', 'is_active']
    search_fields = ['name', 'barcode']
    ordering      = ['name']

class OrderItemInline(admin.TabularInline):
    model  = OrderItem
    extra  = 1
    fields = ['product', 'quantity', 'unit_price']

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display  = ['pk', 'cashier', 'status', 'created_at']
    list_filter   = ['status']
    search_fields = ['cashier', 'notes']
    ordering      = ['-created_at']
    inlines       = [OrderItemInline]

# --- DELETE EVERYTHING BELOW THIS LINE ---