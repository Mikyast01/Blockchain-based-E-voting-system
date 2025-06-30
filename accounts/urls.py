from django.urls import path
from .views import RegisterUserView,  MyLoginView,agent,Observer,admin
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    path('register/', RegisterUserView.as_view(), name='register'),
    path('update/me/', RegisterUserView.as_view(), name='update_user'),
    path('login/', MyLoginView.as_view(), name='token_obtain_pair'),
    path('login/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path ('observer/',Observer.as_view(), name="observer"),
    path('agent/create/', agent.as_view(), name='create_agent' ),
    path('admin/create/', admin.as_view(), name='create_admin' ),
    path('admin/delete/<str:pk>/', admin.as_view(), name='delete_admin' ),
    path('admin/', admin.as_view(), name='list_admin' ),
]
