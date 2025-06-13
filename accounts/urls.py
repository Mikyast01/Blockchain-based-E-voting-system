from django.urls import path
from .views import RegisterUserView,  MyLoginView,agent,Observer
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    path('register/', RegisterUserView.as_view(), name='register'),
    path('login/', MyLoginView.as_view(), name='token_obtain_pair'),
    path('login/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path ('observer/',Observer.as_view(), name="observer"),
    path('agent/create/', agent.as_view(), name='create_agent' ),
]
