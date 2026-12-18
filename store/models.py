from django.db import models
from django.core.validators import RegexValidator, MinValueValidator
from django.conf import settings

# 會員等級選項
LEVEL_CHOICES = [
    ('1', '普通會員'),
    ('2', '優質會員'),
    ('3', 'VIP會員'),
]

class User(models.Model):
    name = models.CharField(max_length=20)
    phone_regex = RegexValidator(regex=r"^\+?1?\d{8,15}$")
    phone = models.CharField(validators=[phone_regex], max_length=16)
    password = models.CharField(max_length=128)
    level = models.CharField(max_length=1, choices=LEVEL_CHOICES, default='1')  # 等級仍用數字儲存
    total_spent = models.PositiveIntegerField(default=0)  # 累積消費金額

    def __str__(self):
        return f"{self.name} ({self.get_level_display()})"

    def get_discount_rate(self):
        if self.level == '3':
            return 0.85
        elif self.level == '2':
            return 0.95
        return 1.0

    def update_level(self):
        """根據 total_spent 自動更新等級"""
        if self.total_spent >= 100000:
            self.level = '3'
        elif self.total_spent >= 50000:
            self.level = '2'
        else:
            self.level = '1'

# 商品分類模型
class Category(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name

# 商品模型
class Product(models.Model):
    name = models.CharField(max_length=100)
    price = models.PositiveIntegerField()
    stock = models.PositiveIntegerField()
    image = models.ImageField(upload_to='uploads/')
    category = models.ForeignKey(Category, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.name} (${self.price})"

# 購物車項目
class CartItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    def __str__(self):
        return f"{self.user.name} - {self.product.name} x {self.quantity}"

# 訂單模型
class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    total_price = models.PositiveIntegerField()

    def __str__(self):
        return f"訂單 #{self.id} - {self.user.name}"

# 訂單明細
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    price = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"

class Admin(models.Model):
    name = models.CharField(max_length=20, unique=True)
    password = models.CharField(max_length=128)

    def __str__(self):
        return f"管理員：{self.name}"
