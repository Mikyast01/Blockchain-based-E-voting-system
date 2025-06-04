from django.contrib import admin
from .models import Organization,OrganizationMember, department
# Register your models here.
admin.site.register(Organization)
admin.site.register(OrganizationMember)
# Register your models here.
admin.site.register(department)