from django.contrib import admin
from .models import *








@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['staff', 'full_names', 'category', 'is_account_locked']
    actions = ['unlock_accounts']

    def unlock_accounts(self, request, queryset):
        updated = queryset.update(is_account_locked=False, failed_login_attempts=0)
        self.message_user(request, f'{updated} account(s) have been unlocked.')
    unlock_accounts.short_description = "Unlock selected accounts"