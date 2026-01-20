"""
Mapping App URLs
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MappingTemplateViewSet, TransformationLogViewSet

router = DefaultRouter()
router.register(r'templates', MappingTemplateViewSet, basename='mapping-templates')
router.register(r'transformations', TransformationLogViewSet, basename='transformations')

urlpatterns = [
    path('', include(router.urls)),
]
