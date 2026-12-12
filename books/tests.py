import json
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Author, Book

User = get_user_model()

PASSWORD = 'S3cure!Pass_2026'


class ModelTests(TestCase):
    def test_author_str(self):
        author = Author.objects.create(first_name='Frank', last_name='Herbert')

        self.assertEqual(str(author), 'Frank Herbert')

    def test_book_str(self):
        book = Book.objects.create(title='Dune', description='d', pages=412, price='9.99')

        self.assertEqual(str(book), 'Dune')


class BaseAPITestCase(APITestCase):
    """Shared fixtures and helpers for the books and authors API tests."""

    def setUp(self):
        self.user = User.objects.create_user(email='reader@example.com', password=PASSWORD)
        self.herbert = Author.objects.create(first_name='Frank', last_name='Herbert')
        self.asimov = Author.objects.create(first_name='Isaac', last_name='Asimov')

    def make_book(self, title='Dune', price='9.99', authors=None, **extra):
        book = Book.objects.create(
            title=title,
            description=extra.pop('description', 'A book.'),
            pages=extra.pop('pages', 100),
            price=price,
            **extra,
        )
        book.authors.set(authors if authors is not None else [self.herbert])
        return book

    def book_payload(self, **overrides):
        data = {
            'title': 'Foundation',
            'description': 'A galactic empire falls.',
            'authors': [self.asimov.id],
            'published_date': '1951-06-01',
            'pages': 255,
            'price': '8.50',
        }
        data.update(overrides)
        return data

    def authenticate(self):
        self.client.force_authenticate(self.user)


class BookPermissionTests(BaseAPITestCase):
    def test_anonymous_can_list_and_retrieve_books(self):
        book = self.make_book()

        list_response = self.client.get(reverse('books-list'))
        detail_response = self.client.get(reverse('books-detail', args=[book.id]))

        self.assertEqual(list_response.status_code, status.HTTP_200_OK)
        self.assertEqual(detail_response.status_code, status.HTTP_200_OK)

    def test_anonymous_cannot_create_book(self):
        response = self.client.post(reverse('books-list'), self.book_payload(), format='json')

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(Book.objects.count(), 0)

    def test_anonymous_cannot_update_or_delete_book(self):
        book = self.make_book()
        url = reverse('books-detail', args=[book.id])

        patch_response = self.client.patch(url, {'title': 'Hacked'}, format='json')
        delete_response = self.client.delete(url)

        self.assertEqual(patch_response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(delete_response.status_code, status.HTTP_401_UNAUTHORIZED)
        book.refresh_from_db()
        self.assertEqual(book.title, 'Dune')

    def test_valid_jwt_grants_write_access(self):
        login = self.client.post(
            reverse('jwt-create'),
            {'email': 'reader@example.com', 'password': PASSWORD},
            format='json',
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")

        response = self.client.post(reverse('books-list'), self.book_payload(), format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_invalid_jwt_is_rejected(self):
        self.client.credentials(HTTP_AUTHORIZATION='Bearer not-a-real-token')

        response = self.client.post(reverse('books-list'), self.book_payload(), format='json')

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class AuthorPermissionTests(BaseAPITestCase):
    """Regression tests: anonymous users must never be able to modify authors."""

    def test_anonymous_can_list_and_retrieve_authors(self):
        list_response = self.client.get(reverse('authors-list'))
        detail_response = self.client.get(reverse('authors-detail', args=[self.herbert.id]))

        self.assertEqual(list_response.status_code, status.HTTP_200_OK)
        self.assertEqual(detail_response.status_code, status.HTTP_200_OK)

    def test_anonymous_cannot_create_author(self):
        response = self.client.post(
            reverse('authors-list'), {'first_name': 'Anon', 'last_name': 'Hacker'}, format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertFalse(Author.objects.filter(first_name='Anon').exists())

    def test_anonymous_cannot_update_author(self):
        url = reverse('authors-detail', args=[self.herbert.id])

        response = self.client.patch(url, {'last_name': 'Edited'}, format='json')

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.herbert.refresh_from_db()
        self.assertEqual(self.herbert.last_name, 'Herbert')

    def test_anonymous_cannot_delete_author(self):
        url = reverse('authors-detail', args=[self.herbert.id])

        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertTrue(Author.objects.filter(id=self.herbert.id).exists())

    def test_authenticated_user_can_create_update_and_delete_author(self):
        self.authenticate()

        created = self.client.post(
            reverse('authors-list'),
            {'first_name': 'Ursula', 'last_name': 'Le Guin', 'birth_date': '1929-10-21'},
            format='json',
        )
        self.assertEqual(created.status_code, status.HTTP_201_CREATED)

        url = reverse('authors-detail', args=[created.data['id']])
        updated = self.client.patch(url, {'last_name': 'Le Guin (updated)'}, format='json')
        self.assertEqual(updated.status_code, status.HTTP_200_OK)
        self.assertEqual(updated.data['last_name'], 'Le Guin (updated)')

        deleted = self.client.delete(url)
        self.assertEqual(deleted.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Author.objects.filter(id=created.data['id']).exists())


class BookCRUDTests(BaseAPITestCase):
    def setUp(self):
        super().setUp()
        self.authenticate()

    def test_create_book_with_authors(self):
        payload = self.book_payload(authors=[self.herbert.id, self.asimov.id])

        response = self.client.post(reverse('books-list'), payload, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['title'], 'Foundation')
        self.assertCountEqual(response.data['author_names'], ['Frank Herbert', 'Isaac Asimov'])
        book = Book.objects.get(id=response.data['id'])
        self.assertCountEqual(book.authors.all(), [self.herbert, self.asimov])

    def test_create_book_with_missing_fields_fails(self):
        response = self.client.post(reverse('books-list'), {'title': 'Only a title'}, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        for field in ('description', 'authors', 'pages', 'price'):
            self.assertIn(field, response.data)

    def test_create_book_with_unknown_author_fails(self):
        response = self.client.post(reverse('books-list'), self.book_payload(authors=[9999]), format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('authors', response.data)

    def test_retrieve_book(self):
        book = self.make_book(title='Dune', authors=[self.herbert])

        response = self.client.get(reverse('books-detail', args=[book.id]))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Dune')
        self.assertEqual(response.data['author_names'], ['Frank Herbert'])

    def test_partial_update_book(self):
        book = self.make_book()

        response = self.client.patch(reverse('books-detail', args=[book.id]), {'price': '12.00'}, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        book.refresh_from_db()
        self.assertEqual(str(book.price), '12.00')

    def test_delete_book(self):
        book = self.make_book()

        response = self.client.delete(reverse('books-detail', args=[book.id]))

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Book.objects.filter(id=book.id).exists())


class BookListFeaturesTests(BaseAPITestCase):
    def setUp(self):
        super().setUp()
        self.url = reverse('books-list')

    def titles(self, response):
        return [book['title'] for book in response.data['results']]

    def test_paginated_response_format(self):
        for i in range(12):
            self.make_book(title=f'Book {i}')

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(set(response.data.keys()), {'links', 'count', 'results'})
        self.assertEqual(response.data['count'], 12)
        self.assertEqual(len(response.data['results']), 10)
        self.assertIsNotNone(response.data['links']['next_page'])
        self.assertIsNone(response.data['links']['previous_page'])

    def test_page_size_parameter(self):
        for i in range(8):
            self.make_book(title=f'Book {i}')

        response = self.client.get(self.url, {'page_size': 3})

        self.assertEqual(len(response.data['results']), 3)
        self.assertEqual(response.data['count'], 8)

    def test_page_size_is_capped_at_100(self):
        Book.objects.bulk_create(
            [Book(title=f'Book {i}', description='d', pages=1, price='1.00') for i in range(105)]
        )

        response = self.client.get(self.url, {'page_size': 1000})

        self.assertEqual(len(response.data['results']), 100)

    def test_search_by_title(self):
        self.make_book(title='Dune')
        self.make_book(title='Foundation', authors=[self.asimov])

        response = self.client.get(self.url, {'search': 'dune'})

        self.assertEqual(self.titles(response), ['Dune'])

    def test_search_by_author_name(self):
        self.make_book(title='Dune', authors=[self.herbert])
        self.make_book(title='Foundation', authors=[self.asimov])

        response = self.client.get(self.url, {'search': 'asimov'})

        self.assertEqual(self.titles(response), ['Foundation'])

    def test_filter_by_author_id(self):
        self.make_book(title='Dune', authors=[self.herbert])
        self.make_book(title='Foundation', authors=[self.asimov])

        response = self.client.get(self.url, {'authors': self.asimov.id})

        self.assertEqual(self.titles(response), ['Foundation'])

    def test_ordering_by_price(self):
        self.make_book(title='Cheap', price='1.00')
        self.make_book(title='Mid', price='5.00')
        self.make_book(title='Expensive', price='9.00')

        ascending = self.client.get(self.url, {'ordering': 'price'})
        descending = self.client.get(self.url, {'ordering': '-price'})

        self.assertEqual(self.titles(ascending), ['Cheap', 'Mid', 'Expensive'])
        self.assertEqual(self.titles(descending), ['Expensive', 'Mid', 'Cheap'])

    def test_default_ordering_is_newest_first(self):
        now = timezone.now()
        old = self.make_book(title='Old')
        middle = self.make_book(title='Middle')
        new = self.make_book(title='New')
        # auto_now_add values can tie on fast machines, so set distinct timestamps explicitly.
        Book.objects.filter(id=old.id).update(created_at=now - timedelta(days=2))
        Book.objects.filter(id=middle.id).update(created_at=now - timedelta(days=1))
        Book.objects.filter(id=new.id).update(created_at=now)

        response = self.client.get(self.url)

        self.assertEqual(self.titles(response), ['New', 'Middle', 'Old'])

    def test_query_count_does_not_grow_with_number_of_books(self):
        url = f'{self.url}?page_size=100'
        self.make_book(title='Book 1', authors=[self.herbert])
        self.make_book(title='Book 2', authors=[self.herbert, self.asimov])
        with CaptureQueriesContext(connection) as few_books:
            self.client.get(url)

        for i in range(3, 11):
            self.make_book(title=f'Book {i}', authors=[self.herbert, self.asimov])
        with CaptureQueriesContext(connection) as many_books:
            response = self.client.get(url)

        self.assertEqual(len(response.data['results']), 10)
        self.assertEqual(len(few_books), len(many_books))


class ApiDocsTests(APITestCase):
    def test_swagger_ui_and_redoc_load(self):
        self.assertEqual(self.client.get(reverse('schema-swagger-ui')).status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get(reverse('schema-redoc')).status_code, status.HTTP_200_OK)

    def test_schema_json_is_valid_and_lists_endpoints(self):
        response = self.client.get('/swagger.json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        schema = json.loads(response.content)
        self.assertIn('/library/api/books/', schema['paths'])
        self.assertIn('/library/api/authors/', schema['paths'])
        self.assertIn('Bearer', schema['securityDefinitions'])