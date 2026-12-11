from django.urls import path
from . import views
from rest_framework_simplejwt.views import TokenRefreshView, TokenVerifyView

urlpatterns = [
    path('registration/', views.RegistrationApiView.as_view(), name='registration'),

    # JWT
    path('jwt/create/', views.CustomTokenObtainPairView.as_view(), name='jwt-create'),
    path('jwt/refresh/', TokenRefreshView.as_view(), name='jwt-refresh'),
    path('jwt/verify/', TokenVerifyView.as_view(), name='jwt-verify '),

    # Reset Password

    path('reset-password/', views.ResetPasswordView.as_view(), name='reset-password'),

]
