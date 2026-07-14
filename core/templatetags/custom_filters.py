"""
Custom template tags for Akuntingku
"""
from django import template
from decimal import Decimal

register = template.Library()


@register.filter(name='format_currency')
def format_currency(value):
    """
    Format a number or Decimal as Indonesian currency string (Rp with dot separators)
    Usage: {{ value|format_currency }}
    """
    if value is None:
        return "Rp 0"

    # Convert to Decimal if needed
    if not isinstance(value, Decimal):
        try:
            value = Decimal(str(value))
        except (ValueError, TypeError):
            return "Rp 0"

    # Format with Indonesian thousand separator (dot)
    int_value = int(value)
    return f"Rp {int_value:,}".replace(",", ".")


@register.filter(name='add_thousands_sep')
def add_thousands_sep(value):
    """
    Add Indonesian thousand separators to a number
    Usage: {{ value|add_thousands_sep }}
    """
    if value is None:
        return "0"

    try:
        int_value = int(float(value))
        return str(int_value).replace(",", ".")
    except (ValueError, TypeError):
        return str(value)


@register.filter
def starts_with(value, arg):
    """Check if a string starts with the given argument"""
    return str(value).startswith(str(arg))
