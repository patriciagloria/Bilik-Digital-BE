from django.contrib import admin
from .models import Campaign

@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display = ('id', 'kandidat', 'visi', 'is_verified', 'is_deleted', 'created_at')
    list_filter = ('is_verified', 'is_deleted')
    search_fields = ('visi', 'misi', 'kandidat__username')
    ordering = ('-created_at',)
    list_editable = ('is_verified',) 
