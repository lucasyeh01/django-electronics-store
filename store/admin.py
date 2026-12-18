from django.contrib import admin
from .models import User, Category, Product, CartItem, Order, OrderItem, Admin

admin.site.register(User)
admin.site.register(Category)
admin.site.register(Product)
admin.site.register(CartItem)
admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(Admin)
