from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.admin.models import LogEntry
from .models import CustomUser, Role

# Register your models here.

class CustomUserAdmin(UserAdmin):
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
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('role')

# Register models normally
admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(Role)