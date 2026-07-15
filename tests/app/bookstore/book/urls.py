from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import AuthorViewSet, CategoryViewSet, BookViewSet, NestedBookViewSet

router = DefaultRouter()
router.register(r'author', AuthorViewSet)
router.register(r'category', CategoryViewSet)
router.register(r'book', BookViewSet)
router.register(r'nestedbook', NestedBookViewSet, basename='nestedbook')

urlpatterns = [
    path('', include(router.urls)),
]
