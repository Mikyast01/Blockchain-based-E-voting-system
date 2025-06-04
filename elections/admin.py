from django.contrib import admin

# Register your models here.
from .models import candidate, Election

admin.site.register(Election)
admin.site.register(candidate)