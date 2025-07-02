from django.urls import path
from .views import createOrganization, createDepartment, createDepartmentHead,createEmployee,JoinOrganizationWithToken

urlpatterns = [
    path('create/', createOrganization.as_view(), name='create-organization'),
    path('update/<int:pk>/', createOrganization.as_view(), name='update-organization'),

    path('create/department-head/', createDepartmentHead.as_view(), name='create-department-head'),
    path('create/employee/', createEmployee.as_view(), name='create-employee'),
    path('create/department/', createDepartment.as_view(), name='create-department'),
    path(
        "join/<uuid:token>/",
        JoinOrganizationWithToken.as_view(),
        name="organization-join-with-token",
    ),
    ]

