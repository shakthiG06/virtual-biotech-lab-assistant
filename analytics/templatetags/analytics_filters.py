"""
Custom template filters for the analytics app.
"""
from django import template

register = template.Library()


@register.filter
def abs_value(value):
    """Return the absolute value of a number."""
    try:
        return abs(float(value))
    except (ValueError, TypeError):
        return value


@register.filter(name='abs')
def abs_filter(value):
    """Return the absolute value of a number (alias)."""
    try:
        return abs(float(value))
    except (ValueError, TypeError):
        return value


@register.filter
def percentage(value, total):
    """Calculate percentage."""
    try:
        if total == 0:
            return 0
        return round((float(value) / float(total)) * 100, 1)
    except (ValueError, TypeError, ZeroDivisionError):
        return 0


@register.filter
def duration_format(minutes):
    """Format duration in minutes to human readable string."""
    try:
        minutes = int(minutes)
        if minutes < 60:
            return f"{minutes} min"
        hours = minutes // 60
        remaining_min = minutes % 60
        if remaining_min == 0:
            return f"{hours} hr"
        return f"{hours} hr {remaining_min} min"
    except (ValueError, TypeError):
        return "0 min"
