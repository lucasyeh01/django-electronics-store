from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('category/<int:category_id>/', views.home, name='category'),
    path('add_to_cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.cart, name='cart'),
    path('remove_from_cart/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    path('myorders/', views.my_orders, name='myorders'),
    path('search/', views.search_category, name='search_category'),
    path('login/', views.login_select, name='login_select'),
    path('login/member/', views.login_member, name='login_member'),
    path('login/admin/', views.login_admin, name='login_admin'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-update/<int:product_id>/', views.admin_update_product, name='admin_update_product'),
    path('cart/update/', views.update_cart, name='update_cart'),
    path('cart/clear/', views.clear_cart, name='clear_cart'),
    path('admin-orders/', views.admin_orders, name='admin_orders'),
    path('userinfo/', views.user_info, name='userinfo'),
    path('admininfo/', views.admin_info, name='admininfo'),
]
