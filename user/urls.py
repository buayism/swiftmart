from django.urls import path
from . import views

urlpatterns = [
    path('logout/', views.logout, name='logout'),
    path('user_logs/', views.user_logs, name='user_logs'),
    path('unlock-account/<int:user_id>/', views.unlock_account, name='unlock_account'),
    path('locked-accounts/', views.locked_accounts_list, name='locked_accounts_list'),
    path('unlock-account/<int:user_id>/', views.unlock_account, name='unlock_account'),
    path('failed-login-attempts/', views.failed_login_attempts_view, name='failed_login_attempts'),
]