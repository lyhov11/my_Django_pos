from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Product, Order, OrderItem
from .forms import OrderItemForm
from django.contrib import messages

@login_required
def product_list(request):
    """បង្ហាញផលិតផល active ទាំងអស់ តម្រៀប A–Z"""
    products = Product.objects.filter(is_active=True)
    return render(request, 'sales/product_list.html', {'products': products})

@login_required
def product_detail(request, pk):
    """បង្ហាញព័ត៌មានលម្អិតសម្រាប់ផលិតផលតែមួយ។ Return 404 ប្រសិនបើរកមិនឃើញ"""
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'sales/product_detail.html', {'product': product})

@login_required
def order_list(request):
    """បង្ហាញការបញ្ជាទិញទាំងអស់ ថ្មីបំផុតមុន"""
    orders = Order.objects.all()
    return render(request, 'sales/order_list.html', {'orders': orders})

@login_required
def create_order(request):
    """Instantly create an open order and jump straight to the add-items page."""
    order = Order.objects.create(
        cashier = request.user,
        status='open',
    )
    return redirect('add_item', pk=order.pk)

@login_required
def cancel_order(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.method == 'POST':
        order.status = 'cancelled' # 1. Update status
        order.save()
        return redirect('order_list') # 2. Redirect to list
    return redirect('add_item', pk=order.pk)

@login_required
def add_item(request, pk):
    """
    Let the cashier add line items to an open order, then mark it paid.
    """
    order = get_object_or_404(Order, pk=pk)

    if request.method == 'POST':
        if order.status != 'open':
            messages.error(request, f"Cannot add items. Order is currently {order.status}.")
            return redirect('add_item', pk=order.pk)

        # --- FIX STARTS HERE ---
        # "Mark as Paid" button logic
        if 'mark_paid' in request.POST:
            # 1. Get the discount value from the hidden input field
            # We use float() because the input comes as a string from the browser
            raw_discount = request.POST.get('discount', '0')
            try:
                order.discount = float(raw_discount)
            except ValueError:
                order.discount = 0.0
            
            # 2. Update status and save
            order.status = 'paid'
            order.save() 
            
            messages.success(request, f"Order #{order.pk} completed successfully!")
            return redirect('order_list')
        # --- FIX ENDS HERE ---

        item_form = OrderItemForm(request.POST)
        if item_form.is_valid():
            item = item_form.save(commit=False)
            item.order = order
            item.unit_price = item.product.price  
            item.save()
        
            product = item.product
            product.stock -= item.quantity
            product.save()
            
            # After adding an item, update the order subtotal/total if needed
            order.save() 
            
            return redirect('add_item', pk=order.pk)
    else:
        item_form = OrderItemForm()

    return render(request, 'sales/add_item.html', {
        'order':     order,
        'item_form': item_form,
        'items':     order.items.select_related('product'),
    })