from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PermissionViewSet, PermissionsByModuleView

router = DefaultRouter()
router.register(r'', PermissionViewSet, basename='permissions')

urlpatterns = [
    path('by-module/', PermissionsByModuleView.as_view(), name='permissions-by-module'),
    path('', include(router.urls)),
]
