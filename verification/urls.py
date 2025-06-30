from django.urls import path


from .views import (
    
    KYCUploadView,
)

urlpatterns = [
 path('upload/', KYCUploadView.as_view(), name='kyc-upload'),
]
