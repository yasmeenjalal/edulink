from django import template

register = template.Library()


@register.filter
def rating_stars(rating):
    full_stars = max(0, min(5, round(float(rating or 0))))
    return "★" * full_stars + "☆" * (5 - full_stars)
