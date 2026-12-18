from django.contrib.auth.hashers import check_password, make_password
from django.shortcuts import render, redirect, get_object_or_404
from .models import Product, Category, User, Order, OrderItem, Admin
from django.utils import timezone
from django.http import HttpResponseRedirect
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.views.decorators.csrf import csrf_exempt

def home(request, category_id=None):
    categories = Category.objects.all()
    if category_id:
        products = Product.objects.filter(category_id=category_id)
    else:
        products = Product.objects.all()
    return render(request, 'home.html', {
        'categories': categories,
        'products': products,
    })

def add_to_cart(request, product_id):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login_select')

    product = Product.objects.get(id=product_id)
    quantity = int(request.POST.get('quantity', 1))

    if quantity > product.stock:
        quantity = product.stock

    cart = request.session.get('cart', {})
    product_key = str(product_id)
    current = cart.get(product_key, 0)
    new_quantity = current + quantity

    # 最大不能超過目前庫存
    final_quantity = min(new_quantity, product.stock)

    # 計算本次要從庫存扣掉幾個（新 - 舊）
    deduct = final_quantity - current
    product.stock -= deduct
    product.save()

    # 更新 session 購物車
    cart[product_key] = final_quantity
    request.session['cart'] = cart

    return redirect('home')

def cart(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return render(request, 'please_login_cart.html')

    cart = request.session.get('cart', {})
    products = Product.objects.filter(id__in=cart.keys())
    cart_items = []
    total = 0
    for product in products:
        quantity = cart[str(product.id)]
        subtotal = product.price * quantity
        total += subtotal
        cart_items.append({
            'product': product,
            'quantity': quantity,
            'subtotal': subtotal
        })
    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'total': total
    })

def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})
    product_key = str(product_id)

    if product_key in cart:
        try:
            product = Product.objects.get(id=product_id)
            quantity = cart[product_key]
            product.stock += quantity  # ✅ 將數量加回庫存
            product.save()

            del cart[product_key]  # ✅ 從購物車刪除
            request.session['cart'] = cart
        except Product.DoesNotExist:
            pass  # 找不到商品就跳過

    return redirect('cart')

def checkout(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login_select')

    cart = request.session.get('cart', {})
    if not cart:
        return redirect('cart')

    products = Product.objects.filter(id__in=cart.keys())
    user = User.objects.get(id=user_id)

    order_items = []
    total = 0

    # 計算原始總金額
    for product in products:
        pid = str(product.id)
        quantity = cart.get(pid, 0)
        subtotal = product.price * quantity
        total += subtotal

        order_items.append({
            'product': product,
            'quantity': quantity,
            'price': product.price
        })

    # 套用會員折扣
    discount = user.get_discount_rate()
    final_total = int(total * discount)

    # 建立訂單（折扣後總金額）
    order = Order.objects.create(user=user, total_price=final_total)

    # 建立訂單項目
    for item in order_items:
        OrderItem.objects.create(
            order=order,
            product=item['product'],
            quantity=item['quantity'],
            price=item['price']
        )

    # 累積總金額 + 自動升級會員等級
    user.total_spent += final_total
    user.update_level()
    user.save()

    # 清空購物車
    request.session['cart'] = {}

    return render(request, 'checkout_success.html', {
        'order': order,
        'order_items': order_items,
        'user': user,  # 傳入使用者給模板顯示等級用
        'original_total': total,
        'final_total': final_total
    })


def login_view(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        password = request.POST.get('password')
        try:
            user = User.objects.get(name=name)
            if not check_password(password or "", user.password):
                raise User.DoesNotExist
            request.session['user_id'] = user.id
            return redirect('home')
        except User.DoesNotExist:
            return render(request, 'login.html', {'error': '帳號或密碼錯誤'})
    return render(request, 'login.html')

def logout_view(request):
    request.session.flush()

    return redirect('home')
def register_view(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        password = request.POST.get('password')
        if User.objects.filter(name=name).exists():
            return render(request, 'register.html', {'error': '此帳號已被使用'})
        user = User.objects.create(name=name, phone=phone, password=make_password(password))
        request.session['user_id'] = user.id  # 自動登入
        return redirect('home')
    return render(request, 'register.html')

def my_orders(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')
    
    user = User.objects.get(id=user_id)
    orders = Order.objects.filter(user=user).order_by('-created_at')
    return render(request, 'myorders.html', {
        'orders': orders
    })

def search_category(request):
    query = request.GET.get('q', '').strip().lower()
    if query:
        category = Category.objects.filter(name__icontains=query).first()
        if category:
            return redirect('category', category.id)
    return redirect('home')

def login_select(request):
    return render(request, 'login_select.html')

def login_member(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        password = request.POST.get('password')
        try:
            user = User.objects.get(name=name)
            if not check_password(password or "", user.password):
                raise User.DoesNotExist
            request.session['user_id'] = user.id
            return redirect('home')
        except User.DoesNotExist:
            return render(request, 'login_member.html', {'error': '帳號或密碼錯誤'})
    return render(request, 'login_member.html')

def login_admin(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        password = request.POST.get('password')
        try:
            admin = Admin.objects.get(name=name)
            if not check_password(password or "", admin.password):
                raise Admin.DoesNotExist
            request.session['admin_id'] = admin.id
            return redirect('admin_dashboard')  # 接下來會建立這個頁面
        except Admin.DoesNotExist:
            return render(request, 'login_admin.html', {'error': '帳號或密碼錯誤'})
    return render(request, 'login_admin.html')

def admin_dashboard(request):
    admin_id = request.session.get('admin_id')
    if not admin_id:
        return redirect('login_admin')

    products = Product.objects.all()
    total_stock = products.aggregate(Sum('stock'))['stock__sum'] or 0

    return render(request, 'admin_dashboard.html', {
        'products': products,
        'total_stock': total_stock
    })

@csrf_exempt
def admin_update_product(request, product_id):
    admin_id = request.session.get('admin_id')
    if not admin_id:
        return redirect('login_admin')

    product = Product.objects.get(id=product_id)
    if request.method == 'POST':
        product.price = request.POST.get('price')
        product.stock = request.POST.get('stock')
        product.save()
    return redirect('admin_dashboard')

def update_cart(request):
    cart = request.session.get('cart', {})
    updated_cart = {}
    product_ids = cart.keys()
    products = Product.objects.filter(id__in=product_ids)

    for product in products:
        pid = str(product.id)
        old_qty = cart.get(pid, 0)
        new_qty = int(request.POST.get(f'quantity_{pid}', old_qty))

        # 差異量（新 - 舊）
        diff = new_qty - old_qty

        if diff != 0:
            # 若 diff > 0 是要加購，需檢查是否有庫存
            if diff > 0 and product.stock >= diff:
                product.stock -= diff
                updated_cart[pid] = new_qty
            # 若 diff < 0 表示減購，需把數量加回庫存
            elif diff < 0:
                product.stock -= diff  # 減負數 = 加回
                updated_cart[pid] = new_qty
            # 若超過庫存，就保持原來的數量
            elif diff > 0 and product.stock < diff:
                updated_cart[pid] = old_qty
        else:
            updated_cart[pid] = old_qty  # 沒變化就照原樣保留

        product.save()

    request.session['cart'] = updated_cart
    return redirect('cart')

@csrf_exempt
def clear_cart(request):
    cart = request.session.get('cart', {})
    for pid, qty in cart.items():
        try:
            product = Product.objects.get(id=int(pid))
            product.stock += qty
            product.save()
        except:
            continue
    request.session['cart'] = {}
    return redirect('cart')

def admin_orders(request):
    admin_id = request.session.get('admin_id')
    if not admin_id:
        return redirect('login_admin')

    query = request.GET.get('q', '').strip()
    orders = Order.objects.all().select_related('user').order_by('-created_at')

    if query:
        orders = orders.filter(user__name__icontains=query)

    return render(request, 'admin_orders.html', {
        'orders': orders,
        'query': query
    })

def user_info(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login_select')
    user = User.objects.get(id=user_id)
    return render(request, 'userinfo.html', {'user': user})

def admin_info(request):
    admin_id = request.session.get('admin_id')
    if not admin_id:
        return redirect('login_admin')
    admin = Admin.objects.get(id=admin_id)
    return render(request, 'admininfo.html', {'admin': admin})
