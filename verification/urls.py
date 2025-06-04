from django.urls import path


from .views import (
    
    IDUploadOCRView,
)

urlpatterns = [
      path('kyc/upload/', IDUploadOCRView.as_view(), name='kyc-upload')
]
