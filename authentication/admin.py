from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Role

# Register your models here.

class CustomUserAdmin(UserAdmin):
    """ Custom Admin Panel for User Management """
    model = CustomUser
    list_display = ('username', 'email', 'role', 'is_approved')
    list_filter = ('role', 'is_approved')
    fieldsets = (
        ('User Info', {'fields': ('username', 'email', 'nama_lengkap', 'nik', 'ktp', 'address', 'provinsi', 'kota_asal')}),
        ('Permissions', {'fields': ('role', 'is_approved', 'is_active', 'is_staff', 'is_superuser')}),
    )
    add_fieldsets = (
        ('New User', {
            'classes': ('wide',),
            'fields': ('username', 'email', 'nama_lengkap', 'password1', 'password2', 'role'),
        }),
    )
    search_fields = ('email', 'username', 'nik')
    ordering = ('email',)

admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(Role)
