from django.urls import path
from .views import HomeConfigView

urlpatterns = [
    path('', HomeConfigView.as_view(), name='home-config'),
]
