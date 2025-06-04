from django.urls import path
from .views import CreateOrganization, CreateDepartment, createDepartmentHead,createEmployee

urlpatterns = [
    path('organizations/create/', CreateOrganization.as_view(), name='create-organization'),
    path('create/department-head/', createDepartmentHead.as_view(), name='create-department-head'),
    path('create/employee/', createEmployee.as_view(), name='create-employee'),
    path('create/department/', CreateDepartment.as_view(), name='create-department'),
]
