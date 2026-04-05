from django import template

register = template.Library()


@register.filter
def split(value, delimiter=','):
    """Split a string by delimiter. Usage: value|split:"," """
    return value.split(delimiter)


@register.filter
def replace(value, arg):
    """Replace characters. Usage: value|replace:"_: " replaces _ with space"""
    if ':' in arg:
        old, new = arg.split(':', 1)
    else:
        old, new = arg, ''
    return str(value).replace(old, new)


@register.filter
def percentage(value):
    """Convert 0-1 float to percentage. Usage: value|percentage"""
    try:
        return round(float(value) * 100, 2)
    except (TypeError, ValueError):
        return 0


@register.filter
def index(sequence, position):
    """Get item at index from sequence."""
    try:
        return sequence[int(position)]
    except (IndexError, TypeError, ValueError):
        return None
