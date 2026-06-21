from django.contrib import admin
from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'auth_provider', 'google_id', 'created_at')
    list_filter = ('auth_provider',)
    search_fields = ('user__username', 'user__email', 'google_id')
