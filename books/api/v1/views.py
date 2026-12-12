from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.permissions import IsAuthenticatedOrReadOnly

from .pagination import CustomPagination
from .serializers import BooksSerializer, AuthorsSerializer
from ...models import Book, Author


class BooksViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticatedOrReadOnly]
    queryset = Book.objects.prefetch_related('authors').order_by('-created_at')
    serializer_class = BooksSerializer
    pagination_class = CustomPagination
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['title', 'authors']
    search_fields = ['title', 'authors__first_name', 'authors__last_name']
    ordering_fields = ['price', 'created_at', 'updated_at']


class AuthorViewSet(viewsets.ModelViewSet):
    queryset = Author.objects.order_by('last_name', 'first_name')
    serializer_class = AuthorsSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    pagination_class = CustomPagination
