from django import template
from store.models import User

register = template.Library()

@register.filter
def get_user_by_id(user_id):
    try:
        return User.objects.get(id=user_id)
    except User.DoesNotExist:
        return ''

@register.filter       
def multiply(value, arg):
    return value * arg

@register.filter
def subtract(value, arg):
    try:
        value = float(value)
        arg = float(arg)
        result = arg - value
        return int(result) if result > 0 else 0
    except:
        return 0
