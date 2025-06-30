from django.urls import path
from .views import CreateOrganization, CreateDepartment, createDepartmentHead,createEmployee

urlpatterns = [
    path('create/', CreateOrganization.as_view(), name='create-organization'),
    path('update/<int:pk>/', CreateOrganization.as_view(), name='update-organization'),

    path('create/department-head/', createDepartmentHead.as_view(), name='create-department-head'),
    path('create/employee/', createEmployee.as_view(), name='create-employee'),
    path('create/department/', CreateDepartment.as_view(), name='create-department'),
]
