from django.contrib import admin
from . import models
from django.contrib.auth.admin import UserAdmin


class CustomUserAdmin(UserAdmin):
    model = models.User
    list_display = ('email', 'is_superuser', 'is_active', 'is_staff')
    list_filter = ('email', 'is_superuser', 'is_active')
    search_fields = ('email',)
    ordering = ('email',)
    fieldsets = (
        ('Authentication', {"fields": ('email', 'password'), }),
        ('Permissions', {"fields": ('is_staff', 'is_active', 'is_superuser'), }),
    )
    add_fieldsets = (
        ('Add user', {'classes': ('wide',),
                      'fields': ('email', 'password1', 'password2', 'is_staff', 'is_active', 'is_superuser')}),
    )


admin.site.register(models.User, CustomUserAdmin)
