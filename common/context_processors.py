from myproduct.mongo_models import *
from django.db.models import Sum, F

def user_profile(request):
    """Context processor for MongoDB User authentication"""
    
    # Check if user is authenticated via MongoDB session
    user_id = request.session.get('user_id')
    
    if not user_id:
        return {
            'user_profile': None, 
            'category_content': None, 
            'role': None,
            'home_url': '/',
        }
    
    try:
        # Get MongoDB User
        from myproduct.mongo_models import User  # Your MongoDB User model
        user = User.objects.get(id=user_id)
        
        # Map MongoDB user category to your existing role system
        # Adjust this mapping based on your needs
        if user.category == 'Admin':
            role = 'President'
        elif user.category == 'Seller':
            role = 'Member'  # Or create a 'Seller' role in get_category_content
        elif user.category == 'Buyer':
            role = 'Member'
        else:
            role = None
        
        category_content = get_category_content(role)
        
        # Determine home URL based on user category
        if user.category == 'Seller':
            home_url = '/my-products/'
        elif user.category == 'Admin':
            home_url = '/admin/'  # or wherever admin should go
        else:  # Buyer or other
            home_url = '/'
        
        return {
            'user_profile': user,  # MongoDB User object
            'category_content': category_content, 
            'role': role,
            'is_seller': user.category == 'Seller',
            'is_admin': user.category == 'Admin',
            'is_buyer': user.category == 'Buyer',
            'home_url': home_url,
        }
        
    except Exception as e:
        print(f"Context processor error: {e}")
        return {
            'user_profile': None, 
            'category_content': None, 
            'role': None,
            'home_url': '/',
        }


def get_category_content(role):
    """Returns navigation and content based on user role"""
    
    if role == 'Seller':
        return {
            'links': [

                {'name': 'Profile', 'url': '/profile/', 'icon_class': 'fas fa-user'},
                {'name': 'Exit', 'url': '/logout/', 'icon_class': 'fas fa-sign-out-alt'},
            ],
        }

    elif role == 'Buyer':
        return {
            'links': [
                {'name': 'Add User', 'url': '/register/', 'icon_class': 'fas fa-user-plus'},
                {'name': 'Profile', 'url': '/profile/', 'icon_class': 'fas fa-user'},
                {'name': 'Exit', 'url': '/logout/', 'icon_class': 'fas fa-sign-out-alt'},
            ],
            'content': [
                {'head': 'You are most welcome to this panel', 'paragraph': 'Content for User Section 1...'},
                {'Costs': 'User Section 2', 'paragraph': 'Content for User Section 2...'},
                {'Sales': 'User Section 3', 'paragraph': 'Content for User Section 3...'},
            ],
        }
    
    else:
        return {
            'links': [
                {'name': 'Home', 'url': '/president_dashboard/', 'icon_class': 'fas fa-home'},
    
                {'name': 'User Logs', 'url': '/user_logs/', 'icon_class': 'fas fa-file-alt'},
                {'name': 'Profile', 'url': '/profile/', 'icon_class': 'fas fa-user'},
                {'name': 'Exit', 'url': '/logout/', 'icon_class': 'fas fa-sign-out-alt'},
            ],
            'content': [
                {'head': 'You are most welcome to this panel', 'paragraph': 'Content for User Section 1...'},
                {'Costs': 'User Section 2', 'paragraph': 'Content for User Section 2...'},
                {'Sales': 'User Section 3', 'paragraph': 'Content for User Section 3...'},
            ],
        }