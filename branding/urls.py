from django.urls import path
from .views import AppBrandingView

urlpatterns = [
    path('', AppBrandingView.as_view(), name='branding-detail'),
]
