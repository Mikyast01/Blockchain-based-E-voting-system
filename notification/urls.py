from .views import NotificationListView
from django.urls import path

urlpatterns = [
    path('notifications', NotificationListView.as_view(), name='notification-list'),
]