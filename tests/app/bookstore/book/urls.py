from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import AuthorViewSet, CategoryViewSet, BookViewSet

router = DefaultRouter()
router.register(r'author', AuthorViewSet)
router.register(r'category', CategoryViewSet)
router.register(r'book', BookViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
