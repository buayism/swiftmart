from django.urls import path
from .mongo_views import *

urlpatterns = [
    path('', mongo_views.landing, name='landing'),
    # More specific patterns first
    path('add/', mongo_views.add_product, name='add_product'),
    path('my-products/', mongo_views.my_products, name='my_products'),
    path('admin/categories/', mongo_views.manage_categories, name='manage_categories'),
    path('admin/units/', mongo_views.manage_units, name='manage_units'),

    # Then the generic item_code patterns at the end
    path('<str:item_code>/', mongo_views.product_detail, name='product_detail'),
    path('<str:item_code>/edit/', mongo_views.edit_product, name='edit_product'),
    path('<str:item_code>/delete/', mongo_views.delete_product, name='delete_product'),
    path('<str:item_code>/add-variant/', mongo_views.add_variant, name='add_variant'),


    path('register/', mongo_views.register, name='register'),
    path('login/', mongo_views.login_view, name='login'),
    path('logout/', mongo_views.logout_view, name='user-logout'),
    path('logout/', mongo_views.logout_view, name='user-logout'),
    path('upgrade-to-seller/', mongo_views.upgrade_to_seller, name='upgrade_to_seller'),
    path('verify-email/<str:token>/', mongo_views.verify_email, name='verify_email'),

    path('add/', mongo_views.add_product, name='add_product'),
    path('my-products/', mongo_views.my_products, name='my_products'),
    path('<str:item_code>/', mongo_views.product_detail, name='product_detail'),
    path('<str:item_code>/edit/', mongo_views.edit_product, name='edit_product'),
    path('<str:item_code>/delete/', mongo_views.delete_product, name='delete_product'),
    
    # Variant management
    path('<str:item_code>/add-variant/', mongo_views.add_variant, name='add_variant'),
    
    # Admin: Category and Unit management



]