from django import template

from care.money import format_rupiah

register = template.Library()
register.filter("rupiah", format_rupiah)
