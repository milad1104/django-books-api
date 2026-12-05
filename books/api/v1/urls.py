from rest_framework import routers
from . import views

router = routers.DefaultRouter()
router.register('books', views.BooksViewSet, basename='books')
router.register('authors', views.AuthorViewSet, basename='authors')

urlpatterns = router.urls
