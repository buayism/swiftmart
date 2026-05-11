from django.urls import path, include
from django.urls import path
from myproduct import mongo_views
from .import views
from django.contrib.admin.views.decorators import staff_member_required

urlpatterns = [

    path('', mongo_views.landing, name='landing'),
    path('register/', mongo_views.register, name='register'),
    path('login/', mongo_views.login_view, name='login'),
    path('logout/', mongo_views.logout_view, name='user-logout'),
    path('logout/', mongo_views.logout_view, name='user-logout'),
    path('upgrade-to-seller/', mongo_views.upgrade_to_seller, name='upgrade_to_seller'),
    path('verify-email/<str:token>/', mongo_views.verify_email, name='verify_email'),

    # Admin Dashboard
    path('dashboard/', mongo_views.admin_dashboard, name='admin_dashboard'),
    path('users-list/', mongo_views.admin_users_list, name='admin_users_list'),
    path('products-list/', mongo_views.admin_products_list, name='admin_products_list'),
    path('categories-list/', mongo_views.admin_categories_list, name='admin_categories_list'),
    path('units-list/', mongo_views.admin_units_list, name='admin_units_list'),
    path('delete-user/<str:user_id>/', mongo_views.admin_delete_user, name='admin_delete_user'),
    
    path('manage-categories/', mongo_views.manage_categories, name='manage_categories'),
    path('category/delete/<str:category_id>/', mongo_views.delete_category, name='delete_category'),
    
    path('units/', mongo_views.manage_units, name='manage_units'),
    path('unit/delete/<str:unit_id>/', mongo_views.delete_unit, name='delete_unit'),

    path('add/', mongo_views.add_product, name='add_product'),
    path('my-products/', mongo_views.my_products, name='my_products'),


    path('category/<str:category_slug>/', mongo_views.category_products, name='category_products'),
    path('product/<str:item_code>/', mongo_views.product_detail, name='product_detail'),
    
    # Cart management
    path('cart/', mongo_views.view_cart, name='view_cart'),
    path('cart/add/', mongo_views.add_to_cart, name='add_to_cart'),
    path('cart/update/<str:cart_id>/', mongo_views.update_cart_quantity, name='update_cart_quantity'),
    path('cart/remove/<str:cart_id>/', mongo_views.remove_from_cart, name='remove_from_cart'),


    path('<str:item_code>/', mongo_views.product_detail, name='product_detail'),
    path('<str:item_code>/edit/', mongo_views.edit_product, name='edit_product'),
    path('<str:item_code>/delete/', mongo_views.delete_product, name='delete_product'),
    
    path('<str:item_code>/add-variant/', mongo_views.add_variant, name='add_variant'),
    



    ]    