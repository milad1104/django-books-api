from rest_framework import pagination
from rest_framework.response import Response


class CustomPagination(pagination.PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100
    page_query_param = 'page'

    def get_paginated_response(self, data):
        return Response({
            'links': {
                'next_page': self.get_next_link(),
                'previous_page': self.get_previous_link()
            },
            'count': self.page.paginator.count,
            'results': data
        })
