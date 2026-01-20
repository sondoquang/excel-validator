"""
Validation App URLs
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ValidationSchemaViewSet, ValidationResultViewSet, DuplicateCheckViewSet

router = DefaultRouter()
router.register(r'schemas', ValidationSchemaViewSet, basename='validation-schemas')
router.register(r'results', ValidationResultViewSet, basename='validation-results')
router.register(r'duplicates', DuplicateCheckViewSet, basename='duplicate-checks')

urlpatterns = [
    path('', include(router.urls)),
]
