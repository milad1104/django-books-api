from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()

PASSWORD = 'S3cure!Pass_2026'
NEW_PASSWORD = 'An0ther!Pass_2026'


class UserModelTests(TestCase):
    def test_create_user_normalizes_email_and_hashes_password(self):
        user = User.objects.create_user(email='Reader@EXAMPLE.com', password=PASSWORD)

        self.assertEqual(user.email, 'Reader@example.com')
        self.assertNotEqual(user.password, PASSWORD)
        self.assertTrue(user.check_password(PASSWORD))
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_create_user_without_email_raises_error(self):
        with self.assertRaises(ValueError):
            User.objects.create_user(email='', password=PASSWORD)

    def test_create_superuser_sets_admin_flags(self):
        admin = User.objects.create_superuser(email='admin@example.com', password=PASSWORD)

        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)
        self.assertTrue(admin.is_active)

    def test_str_returns_email(self):
        user = User.objects.create_user(email='reader@example.com', password=PASSWORD)

        self.assertEqual(str(user), 'reader@example.com')


class RegistrationTests(APITestCase):
    def setUp(self):
        self.url = reverse('registration')

    def payload(self, **overrides):
        data = {'email': 'reader@example.com', 'password': PASSWORD, 'password1': PASSWORD}
        data.update(overrides)
        return data

    def test_register_creates_user(self):
        response = self.client.post(self.url, self.payload(), format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data, {'email': 'reader@example.com'})
        user = User.objects.get(email='reader@example.com')
        self.assertTrue(user.check_password(PASSWORD))

    def test_register_does_not_expose_password(self):
        response = self.client.post(self.url, self.payload(), format='json')

        self.assertNotIn('password', response.data)
        self.assertNotIn('password1', response.data)

    def test_register_with_mismatched_passwords_fails(self):
        response = self.client.post(self.url, self.payload(password1='something-else'), format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(User.objects.filter(email='reader@example.com').exists())

    def test_register_with_weak_password_fails(self):
        response = self.client.post(self.url, self.payload(password='123', password1='123'), format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(User.objects.filter(email='reader@example.com').exists())

    def test_register_with_existing_email_fails(self):
        User.objects.create_user(email='reader@example.com', password=PASSWORD)

        response = self.client.post(self.url, self.payload(), format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('email', response.data)

    def test_register_with_invalid_email_fails(self):
        response = self.client.post(self.url, self.payload(email='not-an-email'), format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('email', response.data)


class JWTTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(email='reader@example.com', password=PASSWORD)

    def login(self, password=PASSWORD):
        return self.client.post(
            reverse('jwt-create'),
            {'email': 'reader@example.com', 'password': password},
            format='json',
        )

    def test_login_returns_tokens_and_user_info(self):
        response = self.login()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
        self.assertEqual(response.data['email'], 'reader@example.com')
        self.assertEqual(response.data['user_id'], self.user.id)

    def test_login_with_wrong_password_fails(self):
        response = self.login(password='wrong-password')

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertNotIn('access', response.data)

    def test_refresh_returns_new_access_token(self):
        refresh = self.login().data['refresh']

        response = self.client.post(reverse('jwt-refresh'), {'refresh': refresh}, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)

    def test_verify_accepts_valid_token(self):
        access = self.login().data['access']

        response = self.client.post(reverse('jwt-verify'), {'token': access}, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_verify_rejects_invalid_token(self):
        response = self.client.post(reverse('jwt-verify'), {'token': 'not-a-real-token'}, format='json')

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class ChangePasswordTests(APITestCase):
    def setUp(self):
        self.url = reverse('change-password')
        self.user = User.objects.create_user(email='reader@example.com', password=PASSWORD)

    def payload(self, **overrides):
        data = {
            'old_password': PASSWORD,
            'new_password': NEW_PASSWORD,
            'new_password1': NEW_PASSWORD,
        }
        data.update(overrides)
        return data

    def test_requires_authentication(self):
        response = self.client.put(self.url, self.payload(), format='json')

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_change_password_success(self):
        self.client.force_authenticate(self.user)

        response = self.client.put(self.url, self.payload(), format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(NEW_PASSWORD))
        self.assertFalse(self.user.check_password(PASSWORD))

    def test_wrong_old_password_fails(self):
        self.client.force_authenticate(self.user)

        response = self.client.put(self.url, self.payload(old_password='wrong-password'), format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(PASSWORD))

    def test_mismatched_new_passwords_fail(self):
        self.client.force_authenticate(self.user)

        response = self.client.put(self.url, self.payload(new_password1='something-else'), format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(PASSWORD))

    def test_weak_new_password_fails(self):
        self.client.force_authenticate(self.user)

        response = self.client.put(self.url, self.payload(new_password='123', new_password1='123'), format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('new_password', response.data)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(PASSWORD))
