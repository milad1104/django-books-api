from rest_framework import serializers
from books.models import Book, Author


class BooksSerializer(serializers.ModelSerializer):
    authors = serializers.PrimaryKeyRelatedField(many=True, queryset=Author.objects.all(), write_only=True)
    author_names = serializers.StringRelatedField(source='authors', many=True, read_only=True)

    class Meta:
        model = Book
        fields = '__all__'


class AuthorsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = '__all__'
