from django.core.paginator import Paginator

from .constants import PAGE_SIZE


def paginate(queryset, page_number):
    return Paginator(queryset, PAGE_SIZE).get_page(page_number)
