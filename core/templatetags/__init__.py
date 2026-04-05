from django import template

register = template.Library()

@register.filter
def split(value, delimiter=','):
    return value.split(delimiter)

@register.filter
def replace(value, arg):
    """Replace first arg char with second arg char: value|replace:"_: " """
    if ':' in arg:
        old, new = arg.split(':', 1)
    else:
        old, new = arg, ''
    return value.replace(old, new)

@register.filter
def mul(value, arg):
    return float(value) * float(arg)

@register.filter
def percentage(value):
    return round(float(value) * 100, 2)
