# ==================== views.py ====================
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import check_password
from .mongo_forms import *
from .mongo_models import *
import secrets
from django.shortcuts import render, redirect, get_object_or_404
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from mongoengine.queryset.visitor import Q
import os
from functools import wraps
from myproduct.utils import mongo_get_or_404
from django.http import Http404
from mongoengine.errors import DoesNotExist
from bson import ObjectId
from django.contrib import messages
from django.db.models import Q


def mongo_login_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        # Check MongoDB session
        user_id = request.session.get('user_id')
        
        if not user_id:
            messages.warning(request, 'Please log in to access this page.')
            next_url = request.get_full_path()
            return redirect(f'/login/?next={next_url}')
        
        # Check if mongo_user exists
        if not hasattr(request, 'mongo_user') or request.mongo_user is None:
            messages.error(request, 'Session expired. Please log in again.')
            return redirect(f'/login/?next={request.get_full_path()}')
            
        return view_func(request, *args, **kwargs)
    return wrapper

def get_mongo_object_or_404(model_class, **kwargs):
    try:
        return model_class.objects.get(**kwargs)
    except DoesNotExist:
        raise Http404(f"{model_class.__name__} not found")

def landing(request):
    """Dynamic landing page with database-driven content"""
    try:
        # Get user for cart count
        user = None
        cart_count = 0
        user_id = request.session.get('user_id')
        if user_id:
            user = User.objects(id=user_id).first()
            if user:
                # Redirect sellers and admins to their respective dashboards
                if user.category == 'Seller':
                    return redirect('my_products')
                elif user.category == 'Admin':
                    return redirect('admin_dashboard')
                cart_count = Cart.objects(user=user).count()
        
        # Get all active categories
        all_categories = Category.objects(is_active=True).order_by('name')
        print(f"DEBUG: Found {len(all_categories)} categories")  # Debug line
        
        categories_with_products = []
        
        for category in all_categories:
            # Count products
            product_count = Item.objects(
                category=category,
                is_active=True
            ).count()
            
            categories_with_products.append({
                'category': category,
                'product_count': product_count
            })
            print(f"DEBUG: Category {category.name} has {product_count} products")  # Debug
        
        # Get Flash Deals
        flash_deals = Item.objects(
            is_flash_deal=True,
            is_active=True
        ).order_by('-created_at').limit(8)
        print(f"DEBUG: Found {len(flash_deals)} flash deals")  # Debug
        
        # Get Featured Products
        featured_products = Item.objects(
            is_featured=True,
            is_active=True
        ).order_by('-created_at').limit(8)
        print(f"DEBUG: Found {len(featured_products)} featured products")  # Debug
        
        # Enrich products with default variant info
        flash_deals_enriched = []
        for product in flash_deals:
            variant = ProductVariant.objects(
                item=product,
                is_active=True
            ).order_by('price').first()
            
            if variant:
                product.default_variant = variant
                flash_deals_enriched.append(product)
        
        featured_products_enriched = []
        for product in featured_products:
            variant = ProductVariant.objects(
                item=product,
                is_active=True
            ).order_by('price').first()
            
            if variant:
                product.default_variant = variant
                featured_products_enriched.append(product)
        
        context = {
            'categories': categories_with_products,
            'flash_deals': flash_deals_enriched,
            'featured_products': featured_products_enriched,
            'user': user,
            'cart_count': cart_count,
            'page_title': 'AgroMarket - Your Agricultural Marketplace'
        }
        
        print(f"DEBUG: Context has {len(categories_with_products)} categories")  # Debug
        
        return render(request, 'products/landing.html', context)
        
    except Exception as e:
        import traceback
        print(f"Landing page error: {e}")
        print(traceback.format_exc())  # Full error trace
        messages.error(request, f'Error loading page: {str(e)}')
        
        # Return minimal context to prevent page crash
        return render(request, 'products/landing.html', {
            'categories': [],
            'flash_deals': [],
            'featured_products': [],
            'user': None,
            'cart_count': 0
        })

def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST, request.FILES)  # Add request.FILES
        if form.is_valid():
            try:
                profile_picture_url = None
                
                # Handle profile picture upload
                if 'profile_picture' in request.FILES:
                    profile_pic = request.FILES['profile_picture']
                    # Generate unique filename
                    ext = profile_pic.name.split('.')[-1]
                    filename = f"profile_pics/{form.cleaned_data['username']}.{ext}"
                    
                    # Save file
                    path = default_storage.save(filename, ContentFile(profile_pic.read()))
                    profile_picture_url = default_storage.url(path)
                
                # Save user with profile picture URL
                user = form.save(profile_picture_url=profile_picture_url)
                
                # Generate verification token
                user.verification_token = secrets.token_urlsafe(32)
                user.save()
                
                # TODO: Send verification email here
                # send_verification_email(user.email, user.verification_token)
                
                messages.success(request, 'Registration successful! Please check your email to verify your account.')
                return redirect('login')
            except Exception as e:
                messages.error(request, f'Registration failed: {str(e)}')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'registration/register.html', {'form': form})


def upgrade_to_seller(request):
    # Custom authentication check for MongoDB
    user_id = request.session.get('user_id')
    if not user_id:
        messages.error(request, 'Please login first')
        return redirect('login')
    
    user = User.objects(id=user_id).first()
    
    if not user:
        messages.error(request, 'User not found. Please login again.')
        return redirect('login')
    
    if user.category == 'Seller':
        messages.info(request, 'You are already a seller')
        return redirect('landing')  
    
    if request.method == 'POST':
        form = UpgradeToSellerForm(request.POST)
        if form.is_valid():
            try:
                user.category = 'Seller'
                user.store_name = form.cleaned_data['store_name']
                user.store_description = form.cleaned_data['store_description']
                user.business_registration_number = form.cleaned_data.get('business_registration_number')
                user.save()
                
                messages.success(request, 'Congratulations! Your account has been upgraded to Seller.')
                return redirect('my_products')  # Redirect to seller's product management page
            except Exception as e:
                messages.error(request, f'Upgrade failed: {str(e)}')
    else:
        form = UpgradeToSellerForm()
    
    return render(request, 'registration/upgrade_to_seller.html', {
        'form': form,
        'user': user
    })


def verify_email(request, token):
    user = User.objects(verification_token=token).first()
    
    if user:
        user.email_verified = True
        user.is_verified = True
        user.verification_token = None
        user.save()
        messages.success(request, 'Email verified successfully! You can now login.')
        return redirect('login')
    else:
        messages.error(request, 'Invalid verification token')
        return redirect('register')


def login_view(request):
    # Redirect if already logged in
    if request.session.get('user_id'):
        next_url = request.GET.get('next', 'landing')
        return redirect(next_url)
    
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            try:
                user = form.user
                
                # Reset failed login attempts
                user.failed_login_attempts = 0
                user.last_login = timezone.now()
                user.last_activity = timezone.now()
                user.login_count += 1
                user.save()
                
                # Set session
                request.session['user_id'] = str(user.id)
                request.session['username'] = user.username
                request.session['user_category'] = user.category
                request.session['user_email'] = user.email
                
                # Set session expiry based on remember_me
                if not form.cleaned_data.get('remember_me'):
                    request.session.set_expiry(0)
                else:
                    request.session.set_expiry(1209600)  # 2 weeks
                
                messages.success(request, f'Welcome back, {user.full_name}!')
                
                # Handle 'next' parameter for redirects after login
                next_url = request.GET.get('next')
                if next_url:
                    return redirect(next_url)
                
                # Default redirects based on user category
                if user.category == 'Admin':
                    return redirect('admin_dashboard')  # Admin goes to dashboard
                elif user.category == 'Seller':
                    return redirect('my_products')
                else:
                    return redirect('landing')
                    
            except Exception as e:
                messages.error(request, f'Login failed: {str(e)}')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, error)
    else:
        form = UserLoginForm()
    
    return render(request, 'registration/login.html', {'form': form})


def logout_view(request):
    user_id = request.session.get('user_id')
    if user_id:
        user = User.objects(id=user_id).first()
        if user:
            user.last_activity = timezone.now()
            user.save()
    
    request.session.flush()
    messages.success(request, 'You have been logged out successfully.')
    return redirect('login')



def add_product(request):
    print(f"User authenticated: {request.user.is_authenticated}")
    print(f"User: {request.user}")
    print(f"User category: {getattr(request.user, 'category', 'No category')}")
    # Check if user is a seller
    if request.user.category != 'Seller':
        messages.error(request, 'Only sellers can add products.')
        return redirect('upgrade_to_seller')
    
    if request.method == 'POST':
        item_form = ItemForm(request.POST)
        variant_form = ProductVariantForm(request.POST, request.FILES)
        
        if item_form.is_valid() and variant_form.is_valid():
            try:
                # Create Item
                category = Category.objects.get(id=item_form.cleaned_data['category'])
                unit = Unit.objects.get(id=item_form.cleaned_data['unit'])
                
                item = Item(
                    item_name=item_form.cleaned_data['item_name'],
                    category=category,
                    unit=unit,
                    description=item_form.cleaned_data.get('description', ''),
                    seller=request.user,
                    store_name=request.user.store_name or request.user.full_name,
                    is_featured=item_form.cleaned_data.get('is_featured', False),
                    meta_title=item_form.cleaned_data.get('meta_title', ''),
                    meta_description=item_form.cleaned_data.get('meta_description', ''),
                    slug=item_form.cleaned_data['item_name'].lower().replace(' ', '-')
                )
                item.save()
                
                # Handle image upload
                image_url = None
                if 'image' in request.FILES:
                    image = request.FILES['image']
                    # Save image to storage
                    filename = f"products/{item.item_code}/{image.name}"
                    path = default_storage.save(filename, ContentFile(image.read()))
                    image_url = default_storage.url(path)
                
                # Create initial variant
                attributes = {}
                if variant_form.cleaned_data.get('size'):
                    attributes['size'] = variant_form.cleaned_data['size']
                if variant_form.cleaned_data.get('color'):
                    attributes['color'] = variant_form.cleaned_data['color']
                if variant_form.cleaned_data.get('weight'):
                    attributes['weight'] = variant_form.cleaned_data['weight']
                
                variant = ProductVariant(
                    item=item,
                    variant_name=variant_form.cleaned_data['variant_name'],
                    price=variant_form.cleaned_data['price'],
                    old_price=variant_form.cleaned_data.get('old_price'),
                    cost_price=variant_form.cleaned_data['cost_price'],
                    quantity=variant_form.cleaned_data['quantity'],
                    low_stock_threshold=variant_form.cleaned_data.get('low_stock_threshold', 10),
                    image=image_url,
                    attributes=attributes,
                    is_default=True  # First variant is always default
                )
                variant.save()
                
                messages.success(request, f'Product "{item.item_name}" added successfully!')
                return redirect('product_detail', item_code=item.item_code)
                
            except Exception as e:
                messages.error(request, f'Error adding product: {str(e)}')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        item_form = ItemForm()
        variant_form = ProductVariantForm()
    
    context = {
        'item_form': item_form,
        'variant_form': variant_form,
        'page_title': 'Add New Product'
    }
    return render(request, 'products/add_product.html', context)

@mongo_login_required
def add_variant(request, item_code):
    """Add additional variant to existing item"""
    # Get the MongoDB user from session
    user_id = request.session.get('user_id')
    user = User.objects(id=user_id).first()
    
    # Find the item owned by this seller
    try:
        item = Item.objects.get(item_code=item_code, seller=user)
    except Item.DoesNotExist:
        messages.error(request, 'Product not found or you do not have permission to edit it.')
        return redirect('my_products')
    
    if request.method == 'POST':
        form = ProductVariantForm(request.POST, request.FILES)
        
        if form.is_valid():
            try:
                # Handle image upload
                image_url = None
                if 'image' in request.FILES:
                    image = request.FILES['image']
                    filename = f"products/{item.item_code}/{image.name}"
                    path = default_storage.save(filename, ContentFile(image.read()))
                    image_url = default_storage.url(path)
                
                # Build attributes
                attributes = {}
                if form.cleaned_data.get('size'):
                    attributes['size'] = form.cleaned_data['size']
                if form.cleaned_data.get('color'):
                    attributes['color'] = form.cleaned_data['color']
                if form.cleaned_data.get('weight'):
                    attributes['weight'] = form.cleaned_data['weight']
                
                # If setting as default, unset other defaults
                is_default = form.cleaned_data.get('is_default', False)
                if is_default:
                    ProductVariant.objects(item=item, is_default=True).update(is_default=False)
                
                variant = ProductVariant(
                    item=item,
                    variant_name=form.cleaned_data['variant_name'],
                    price=form.cleaned_data['price'],
                    old_price=form.cleaned_data.get('old_price'),
                    cost_price=form.cleaned_data['cost_price'],
                    quantity=form.cleaned_data['quantity'],
                    low_stock_threshold=form.cleaned_data.get('low_stock_threshold', 10),
                    image=image_url,
                    attributes=attributes,
                    is_default=is_default
                )
                variant.save()
                
                messages.success(request, 'Variant added successfully!')
                return redirect('product_detail', item_code=item.item_code)
                
            except Exception as e:
                messages.error(request, f'Error adding variant: {str(e)}')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ProductVariantForm()
    
    context = {
        'form': form,
        'item': item,
        'page_title': f'Add Variant to {item.item_name}'
    }
    return render(request, 'products/add_variant.html', context)

@mongo_login_required
def my_products(request):
    """List seller's products"""
    if request.user.category != 'Seller':
        messages.error(request, 'Only sellers can view this page.')
        return redirect('home')
    
    items = Item.objects(seller=request.user, deleted_at=None).order_by('-created_at')
    
    # Get variant counts for each item
    items_with_variants = []
    for item in items:
        variant_count = ProductVariant.objects(item=item).count()
        items_with_variants.append({
            'item': item,
            'variant_count': variant_count
        })
    
    context = {
        'items': items_with_variants,
        'page_title': 'My Products'
    }
    return render(request, 'products/my_products.html', context)

def product_detail(request, item_code):
    # Add manual authentication
    user_id = request.session.get('user_id')
    user = None
    
    if user_id:
        user = User.objects(id=user_id).first()
    
    item = get_mongo_object_or_404(Item, item_code=item_code)
    variants = ProductVariant.objects(item=item, is_active=True)
    
    # Check if current user is the seller
    is_owner = user and user == item.seller
    
    context = {
        'item': item,
        'variants': variants,
        'is_owner': is_owner,
        'page_title': item.item_name,
        'user': user
    }
    return render(request, 'products/product_detail.html', context)

@mongo_login_required
def edit_product(request, item_code):
    """Edit product information"""
    # Get the MongoDB user from session
    user_id = request.session.get('user_id')
    user = User.objects(id=user_id).first()
    
    # Find the item owned by this seller
    try:
        item = Item.objects.get(item_code=item_code, seller=user)
    except Item.DoesNotExist:
        messages.error(request, 'Product not found or you do not have permission to edit it.')
        return redirect('my_products')
    
    if request.method == 'POST':
        form = ItemForm(request.POST)
        
        if form.is_valid():
            try:
                category = Category.objects.get(id=form.cleaned_data['category'])
                unit = Unit.objects.get(id=form.cleaned_data['unit'])
                
                item.item_name = form.cleaned_data['item_name']
                item.category = category
                item.unit = unit
                item.description = form.cleaned_data.get('description', '')
                item.is_featured = form.cleaned_data.get('is_featured', False)
                item.meta_title = form.cleaned_data.get('meta_title', '')
                item.meta_description = form.cleaned_data.get('meta_description', '')
                item.slug = form.cleaned_data['item_name'].lower().replace(' ', '-')
                item.save()
                
                messages.success(request, 'Product updated successfully!')
                return redirect('product_detail', item_code=item.item_code)
                
            except Exception as e:
                messages.error(request, f'Error updating product: {str(e)}')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        # Pre-fill form with existing data
        initial_data = {
            'item_name': item.item_name,
            'category': str(item.category.id),
            'unit': str(item.unit.id),
            'description': item.description,
            'is_featured': item.is_featured,
            'meta_title': item.meta_title,
            'meta_description': item.meta_description
        }
        form = ItemForm(initial=initial_data)
    
    context = {
        'form': form,
        'item': item,
        'page_title': f'Edit {item.item_name}'
    }
    return render(request, 'products/edit_product.html', context)

@mongo_login_required
def delete_product(request, item_code):
    """Soft delete product"""
    # Get the MongoDB user from session
    user_id = request.session.get('user_id')
    user = User.objects(id=user_id).first()
    
    # Find the item owned by this seller
    try:
        item = Item.objects.get(item_code=item_code, seller=user)
    except Item.DoesNotExist:
        messages.error(request, 'Product not found or you do not have permission to delete it.')
        return redirect('my_products')
    
    if request.method == 'POST':
        from django.utils import timezone
        item.deleted_at = timezone.now()
        item.is_active = False
        item.save()
        
        messages.success(request, f'Product "{item.item_name}" deleted successfully!')
        return redirect('my_products')
    
    context = {
        'item': item,
        'page_title': f'Delete {item.item_name}'
    }
    return render(request, 'products/delete_product.html', context)

@mongo_login_required
def edit_variant(request, variant_id):
    """Edit product variant"""
    # Get the MongoDB user from session
    user_id = request.session.get('user_id')
    user = User.objects(id=user_id).first()
    
    try:
        variant = ProductVariant.objects.get(id=variant_id)
    except ProductVariant.DoesNotExist:
        messages.error(request, 'Variant not found.')
        return redirect('my_products')
    
    # Check if user owns this product
    if user != variant.item.seller:
        messages.error(request, 'You do not have permission to edit this variant.')
        return redirect('my_products')
    
    if request.method == 'POST':
        form = ProductVariantForm(request.POST, request.FILES)
        
        if form.is_valid():
            try:
                # Handle image upload
                if 'image' in request.FILES:
                    image = request.FILES['image']
                    filename = f"products/{variant.item.item_code}/{image.name}"
                    path = default_storage.save(filename, ContentFile(image.read()))
                    variant.image = default_storage.url(path)
                
                # Update attributes
                attributes = {}
                if form.cleaned_data.get('size'):
                    attributes['size'] = form.cleaned_data['size']
                if form.cleaned_data.get('color'):
                    attributes['color'] = form.cleaned_data['color']
                if form.cleaned_data.get('weight'):
                    attributes['weight'] = form.cleaned_data['weight']
                
                # If setting as default, unset other defaults
                is_default = form.cleaned_data.get('is_default', False)
                if is_default and not variant.is_default:
                    ProductVariant.objects(item=variant.item, is_default=True).update(is_default=False)
                
                # Update variant
                variant.variant_name = form.cleaned_data['variant_name']
                variant.price = form.cleaned_data['price']
                variant.old_price = form.cleaned_data.get('old_price')
                variant.cost_price = form.cleaned_data['cost_price']
                variant.quantity = form.cleaned_data['quantity']
                variant.low_stock_threshold = form.cleaned_data.get('low_stock_threshold', 10)
                variant.attributes = attributes
                variant.is_default = is_default
                variant.save()
                
                messages.success(request, 'Variant updated successfully!')
                return redirect('product_detail', item_code=variant.item.item_code)
                
            except Exception as e:
                messages.error(request, f'Error updating variant: {str(e)}')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        # Pre-fill form
        initial_data = {
            'variant_name': variant.variant_name,
            'price': variant.price,
            'old_price': variant.old_price,
            'cost_price': variant.cost_price,
            'quantity': variant.quantity,
            'low_stock_threshold': variant.low_stock_threshold,
            'is_default': variant.is_default,
            'size': variant.attributes.get('size', ''),
            'color': variant.attributes.get('color', ''),
            'weight': variant.attributes.get('weight', ''),
        }
        form = ProductVariantForm(initial=initial_data)
    
    context = {
        'form': form,
        'variant': variant,
        'item': variant.item,
        'page_title': f'Edit Variant: {variant.variant_name}'
    }
    return render(request, 'products/edit_variant.html', context)

@mongo_login_required
def delete_variant(request, variant_id):
    """Delete product variant"""
    # Get the MongoDB user from session
    user_id = request.session.get('user_id')
    user = User.objects(id=user_id).first()
    
    try:
        variant = ProductVariant.objects.get(id=variant_id)
    except ProductVariant.DoesNotExist:
        messages.error(request, 'Variant not found.')
        return redirect('my_products')
    
    # Check if user owns this product
    if user != variant.item.seller:
        messages.error(request, 'You do not have permission to delete this variant.')
        return redirect('my_products')
    
    # Check if this is the last variant
    variant_count = ProductVariant.objects(item=variant.item).count()
    if variant_count <= 1:
        messages.error(request, 'Cannot delete the last variant. Delete the entire product instead.')
        return redirect('product_detail', item_code=variant.item.item_code)
    
    if request.method == 'POST':
        item_code = variant.item.item_code
        variant_name = variant.variant_name
        
        # If deleting default variant, set another as default
        if variant.is_default:
            other_variant = ProductVariant.objects(item=variant.item, id__ne=variant.id).first()
            if other_variant:
                other_variant.is_default = True
                other_variant.save()
        
        variant.delete()
        messages.success(request, f'Variant "{variant_name}" deleted successfully!')
        return redirect('product_detail', item_code=item_code)
    
    context = {
        'variant': variant,
        'page_title': f'Delete Variant: {variant.variant_name}'
    }
    return render(request, 'products/delete_variant.html', context)

# Admin views for managing categories and units
# Replace @login_required and request.user with session checks

def manage_categories(request):
    # Custom authentication check
    user_id = request.session.get('user_id')
    if not user_id:
        messages.error(request, 'Please login first')
        return redirect('login')
    
    user = User.objects(id=user_id).first()
    if not user:
        messages.error(request, 'User not found. Please login again.')
        return redirect('login')
    
    if user.category not in ['Admin', 'Seller']:
        messages.error(request, 'Access denied. Only admins and sellers can manage categories.')
        return redirect('landing')
    
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            try:
                Category(
                    name=form.cleaned_data['name'],
                    slug=form.cleaned_data['name'].lower().replace(' ', '-'),
                    description=form.cleaned_data.get('description', ''),
                    icon=form.cleaned_data.get('icon', '')
                ).save()
                messages.success(request, 'Category added successfully!')
                return redirect('manage_categories')
            except Exception as e:
                messages.error(request, f'Error adding category: {str(e)}')
    else:
        form = CategoryForm()
    
    categories = Category.objects.order_by('name')
    context = {
        'form': form,
        'categories': categories,
        'page_title': 'Manage Categories',
        'user': user  # Pass user to template
    }
    return render(request, 'products/manage_categories.html', context)


def manage_units(request):
    # Custom authentication check
    user_id = request.session.get('user_id')
    if not user_id:
        messages.error(request, 'Please login first')
        return redirect('login')
    
    user = User.objects(id=user_id).first()
    if not user:
        messages.error(request, 'User not found. Please login again.')
        return redirect('login')
    
    if user.category not in ['Admin', 'Seller']:
        messages.error(request, 'Access denied. Only admins and sellers can manage units.')
        return redirect('landing')
    
    if request.method == 'POST':
        form = UnitForm(request.POST)
        if form.is_valid():
            try:
                Unit(
                    name=form.cleaned_data['name'],
                    abbreviation=form.cleaned_data['abbreviation']
                ).save()
                messages.success(request, 'Unit added successfully!')
                return redirect('manage_units')
            except Exception as e:
                messages.error(request, f'Error adding unit: {str(e)}')
    else:
        form = UnitForm()
    
    units = Unit.objects.order_by('name')
    context = {
        'form': form,
        'units': units,
        'page_title': 'Manage Units',
        'user': user  # Pass user to template
    }
    return render(request, 'products/manage_units.html', context)

# Public views for browsing products
def all_products(request):
    """Display all active products"""
    items = Item.objects(is_active=True, deleted_at=None).order_by('-created_at')
    
    # Filter by category if provided
    category_slug = request.GET.get('category')
    if category_slug:
        try:
            category = Category.objects.get(slug=category_slug)
            items = items.filter(category=category)
        except Category.DoesNotExist:
            pass
    
    # Search functionality
    search_query = request.GET.get('q')
    if search_query:
        items = items.filter(
            Q(item_name__icontains=search_query) | 
            Q(description__icontains=search_query)
        )
    
    context = {
        'items': items,
        'page_title': 'All Products',
        'search_query': search_query
    }
    return render(request, 'products/all_products.html', context)

def product_detail_public(request, item_code):
    """Public product detail view"""
    try:
        item = Item.objects.get(item_code=item_code, is_active=True, deleted_at=None)
    except Item.DoesNotExist:
        messages.error(request, 'Product not found.')
        return redirect('landing')
    variants = ProductVariant.objects(item=item, is_active=True)
    
    # Get default variant or first variant
    default_variant = variants.filter(is_default=True).first() or variants.first()
    
    context = {
        'item': item,
        'variants': variants,
        'default_variant': default_variant,
        'is_owner': request.user.is_authenticated and request.user == item.seller,
        'page_title': item.item_name
    }
    return render(request, 'products/product_detail_public.html', context)




def delete_category(request, category_id):
    # Authentication check
    user_id = request.session.get('user_id')
    if not user_id:
        messages.error(request, 'Please login first')
        return redirect('login')
    
    user = User.objects(id=user_id).first()
    if not user:
        messages.error(request, 'User not found. Please login again.')
        return redirect('login')
    
    if user.category not in ['Admin', 'Seller']:
        messages.error(request, 'Access denied. Only admins and sellers can delete categories.')
        return redirect('landing')
    
    try:
        # Try to get category by ObjectId or string id
        try:
            category = Category.objects(id=ObjectId(category_id)).first()
        except:
            category = Category.objects(id=category_id).first()
        
        if not category:
            messages.error(request, 'Category not found.')
            return redirect('manage_categories')
        
        # Check if category is being used by any products
        products_count = Item.objects(category=category).count()
        if products_count > 0:
            messages.warning(request, f'Cannot delete "{category.name}". It is being used by {products_count} product(s).')
            return redirect('manage_categories')
        
        category_name = category.name
        category.delete()
        messages.success(request, f'Category "{category_name}" deleted successfully!')
        
    except Exception as e:
        messages.error(request, f'Error deleting category: {str(e)}')
        print(f"Delete error: {e}")  # Debug print
    
    return redirect('manage_categories')


def delete_unit(request, unit_id):
    # Authentication check
    user_id = request.session.get('user_id')
    if not user_id:
        messages.error(request, 'Please login first')
        return redirect('login')
    
    user = User.objects(id=user_id).first()
    if not user:
        messages.error(request, 'User not found. Please login again.')
        return redirect('login')
    
    if user.category not in ['Admin', 'Seller']:
        messages.error(request, 'Access denied. Only admins and sellers can delete units.')
        return redirect('landing')
    
    try:
        # Try to get unit by ObjectId or string id
        try:
            unit = Unit.objects(id=ObjectId(unit_id)).first()
        except:
            unit = Unit.objects(id=unit_id).first()
        
        if not unit:
            messages.error(request, 'Unit not found.')
            return redirect('manage_units')
        
        # Check if unit is being used by any product variants
        variants_count = ProductVariant.objects(unit=unit).count()
        if variants_count > 0:
            messages.warning(request, f'Cannot delete "{unit.name}". It is being used by {variants_count} product variant(s).')
            return redirect('manage_units')
        
        unit_name = unit.name
        unit.delete()
        messages.success(request, f'Unit "{unit_name}" deleted successfully!')
        
    except Exception as e:
        messages.error(request, f'Error deleting unit: {str(e)}')
        print(f"Delete error: {e}")  # Debug print
    
    return redirect('manage_units')

def category_products(request, category_slug):
    try:
        # Get the category by slug
        category = Category.objects(slug=category_slug).first()
        
        if not category:
            messages.error(request, 'Category not found.')
            return redirect('landing')
        
        print(f"DEBUG: Loading category: {category.name}")  # Debug
        
        # Get all active products in THIS category only
        products = Item.objects(
            category=category,  # Filter by THIS category
            is_active=True
        ).order_by('-created_at')
        
        print(f"DEBUG: Found {len(products)} products in {category.name}")  # Debug
        
        # Enrich products with default variant
        enriched_products = []
        for product in products:
            variant = ProductVariant.objects(
                item=product,
                is_active=True
            ).order_by('price').first()  # Changed from selling_price
            
            if variant:
                product.default_variant = variant
                enriched_products.append(product)
                print(f"DEBUG: Product {product.item_name} - {variant.price}")  # Changed from selling_price
        
        # Get user for cart count
        user = None
        cart_count = 0
        user_id = request.session.get('user_id')
        if user_id:
            user = User.objects(id=user_id).first()
            if user:
                cart_count = Cart.objects(user=user).count()
        
        context = {
            'category': category,
            'products': enriched_products,
            'page_title': category.name,
            'user': user,
            'cart_count': cart_count
        }
        
        return render(request, 'products/category_products.html', context)
        
    except Exception as e:
        import traceback
        print(f"Category products error: {e}")
        print(traceback.format_exc())
        messages.error(request, f'Error loading products: {str(e)}')
        return redirect('products/landing.html')
        
    except Exception as e:
        import traceback
        print(f"Category products error: {e}")
        print(traceback.format_exc())
        messages.error(request, f'Error loading products: {str(e)}')
        return redirect('products/landing.html')


def product_detail(request, item_code):
    try:
        item = Item.objects(item_code=item_code, is_active=True).first()
        if not item:
            messages.error(request, 'Product not found.')
            return redirect('landing')
        
        # Get all active variants
        variants = ProductVariant.objects(item=item, is_active=True).order_by('selling_price')
        
        # Get product images
        images = ProductImage.objects(item=item).order_by('display_order', '-is_primary')
        primary_image = images.filter(is_primary=True).first()
        
        # Get user for cart
        user = None
        cart_count = 0
        user_id = request.session.get('user_id')
        if user_id:
            user = User.objects(id=user_id).first()
            if user:
                cart_count = Cart.objects(user=user).count()
        
        # Check if user is the seller
        is_owner = user and user == item.seller
        
        context = {
            'item': item,
            'variants': variants,
            'images': images,
            'primary_image': primary_image,
            'is_owner': is_owner,
            'page_title': item.item_name,
            'user': user,
            'cart_count': cart_count,
            'form': AddToCartForm()
        }
        return render(request, 'products/product_detail.html', context)
        
    except Exception as e:
        messages.error(request, f'Error loading product: {str(e)}')
        return redirect('landing')


def add_to_cart(request):
    """Add product variant to cart"""
    if request.method != 'POST':
        messages.error(request, 'Invalid request method.')
        return redirect('landing')
    
    # Check authentication
    user_id = request.session.get('user_id')
    if not user_id:
        messages.warning(request, 'Please login to add items to cart.')
        return redirect('login')
    
    user = User.objects(id=user_id).first()
    if not user:
        messages.error(request, 'User not found.')
        return redirect('login')
    
    try:
        form = AddToCartForm(request.POST)
        if form.is_valid():
            variant_id = form.cleaned_data['variant_id']
            quantity = form.cleaned_data['quantity']
            
            # Get variant
            try:
                variant = ProductVariant.objects(id=ObjectId(variant_id)).first()
            except:
                variant = ProductVariant.objects(id=variant_id).first()
            
            if not variant:
                messages.error(request, 'Product variant not found.')
                return redirect('landing')
            
            # Check stock
            if variant.quantity < quantity:
                messages.error(request, f'Only {variant.quantity} units available in stock.')
                return redirect('product_detail', item_code=variant.item.item_code)
            
            # Check if item already in cart
            existing_cart = Cart.objects(user=user, variant=variant).first()
            
            if existing_cart:
                # Update quantity
                new_quantity = existing_cart.quantity + quantity
                if new_quantity > variant.quantity:
                    messages.error(request, f'Cannot add more. Only {variant.quantity} units available.')
                else:
                    existing_cart.quantity = new_quantity
                    existing_cart.save()
                    messages.success(request, f'Updated cart quantity to {new_quantity}.')
            else:
                # Create new cart item
                Cart(
                    user=user,
                    variant=variant,
                    quantity=quantity
                ).save()
                messages.success(request, f'{variant.item.item_name} added to cart!')
            
            # Redirect back to product or category
            next_url = request.POST.get('next', '/')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid form data.')
            return redirect('landing')
            
    except Exception as e:
        messages.error(request, f'Error adding to cart: {str(e)}')
        return redirect('landing')


def view_cart(request):
    user_id = request.session.get('user_id')
    if not user_id:
        messages.warning(request, 'Please login to view your cart.')
        return redirect('login')
    
    user = User.objects(id=user_id).first()
    if not user:
        messages.error(request, 'User not found.')
        return redirect('login')
    
    try:
        cart_items = Cart.objects(user=user).order_by('-added_at')
        
        # Calculate totals
        total = sum(item.subtotal for item in cart_items)
        cart_count = len(cart_items)
        
        context = {
            'cart_items': cart_items,
            'total': total,
            'cart_count': cart_count,
            'user': user,
            'page_title': 'Shopping Cart'
        }
        return render(request, 'products/cart.html', context)
        
    except Exception as e:
        messages.error(request, f'Error loading cart: {str(e)}')
        return redirect('landing')


def update_cart_quantity(request, cart_id):
    if request.method != 'POST':
        return redirect('view_cart')
    
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')
    
    user = User.objects(id=user_id).first()
    
    try:
        cart_item = Cart.objects(id=ObjectId(cart_id), user=user).first()
        if not cart_item:
            messages.error(request, 'Cart item not found.')
            return redirect('view_cart')
        
        action = request.POST.get('action')
        
        if action == 'increase':
            if cart_item.quantity < cart_item.variant.stock_quantity:
                cart_item.quantity += 1
                cart_item.save()
            else:
                messages.warning(request, 'Maximum stock quantity reached.')
        
        elif action == 'decrease':
            if cart_item.quantity > 1:
                cart_item.quantity -= 1
                cart_item.save()
            else:
                messages.warning(request, 'Minimum quantity is 1.')
        
        return redirect('view_cart')
        
    except Exception as e:
        messages.error(request, f'Error updating cart: {str(e)}')
        return redirect('view_cart')


def remove_from_cart(request, cart_id):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')
    
    user = User.objects(id=user_id).first()
    
    try:
        cart_item = Cart.objects(id=ObjectId(cart_id), user=user).first()
        if cart_item:
            item_name = cart_item.variant.item.item_name
            cart_item.delete()
            messages.success(request, f'{item_name} removed from cart.')
        else:
            messages.error(request, 'Cart item not found.')
            
    except Exception as e:
        messages.error(request, f'Error removing item: {str(e)}')
    
    return redirect('view_cart')


def admin_dashboard(request):
    """Admin Dashboard with system statistics and quick access panel"""
    # Authentication check - only admins can access
    user_id = request.session.get('user_id')
    if not user_id:
        messages.error(request, 'Please login first')
        return redirect('login')
    
    user = User.objects(id=user_id).first()
    if not user:
        messages.error(request, 'User not found. Please login again.')
        return redirect('login')
    
    if user.category != 'Admin':
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('landing')
    
    try:
        # Use raw MongoDB queries to avoid field mismatch issues
        from pymongo import MongoClient
        client = MongoClient("mongodb+srv://marlon:Mongo2604@cluster0.8m2lu.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")
        db = client.nup
        
        # System Statistics using raw MongoDB
        total_users = db.users.count_documents({})
        total_admins = db.users.count_documents({"category": "Admin"})
        total_sellers = db.users.count_documents({"category": "Seller"})
        # Buyers = all users who are NOT admins and NOT sellers
        total_buyers = total_users - total_admins - total_sellers
        
        # Try to get other stats, fallback to 0 if there are issues
        try:
            total_products = Item.objects(is_active=True).count()
            total_categories = Category.objects(is_active=True).count()
            total_units = Unit.objects.count()
            active_products = Item.objects(is_active=True, deleted_at=None).count()
            inactive_products = Item.objects(is_active=False).count()
        except:
            # Fallback values if MongoEngine queries fail
            total_products = 0
            total_categories = 0
            total_units = 0
            active_products = 0
            inactive_products = 0
        
        stats = {
            'total_users': total_users,
            'total_buyers': total_buyers,
            'total_sellers': total_sellers,
            'total_admins': total_admins,
            'total_products': total_products,
            'total_categories': total_categories,
            'total_units': total_units,
            'active_products': active_products,
            'inactive_products': inactive_products,
        }
        
        # Recent Activity (last 10 users and products)
        recent_users = User.objects.order_by('-created_at')[:5]
        recent_products = Item.objects(is_active=True).order_by('-created_at')[:5]
        
        # Categories with product counts
        categories_stats = []
        for category in Category.objects(is_active=True):
            product_count = Item.objects(category=category, is_active=True).count()
            categories_stats.append({
                'name': category.name,
                'count': product_count,
                'icon': category.icon or 'fa-folder'
            })
        
        context = {
            'page_title': 'Admin Dashboard',
            'user': user,
            'stats': stats,
            'recent_users': recent_users,
            'recent_products': recent_products,
            'categories_stats': categories_stats[:6],  # Top 6 categories
        }
        
        return render(request, 'admin/admin_dashboard.html', context)
        
    except Exception as e:
        messages.error(request, f'Error loading dashboard: {str(e)}')
        return redirect('manage_categories')


def admin_users_list(request):
    """List all users for admin"""
    user_id = request.session.get('user_id')
    if not user_id:
        messages.error(request, 'Please login first')
        return redirect('login')
    
    user = User.objects(id=user_id).first()
    if not user or user.category != 'Admin':
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('landing')
    
    try:
        # Get filter parameters
        role_filter = request.GET.get('role', 'all')
        
        # Use raw MongoDB queries to avoid schema issues
        from pymongo import MongoClient
        client = MongoClient("mongodb+srv://marlon:Mongo2604@cluster0.8m2lu.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")
        db = client.nup
        
        # Build query filter
        query_filter = {}
        if role_filter == 'buyers':
            # Buyers = all users who are NOT admins and NOT sellers
            query_filter = {"category": {"$nin": ["Admin", "Seller"]}}
        elif role_filter == 'sellers':
            query_filter = {"category": "Seller"}  
        elif role_filter == 'admins':
            query_filter = {"category": "Admin"}
        
        # Get users from MongoDB directly
        users_cursor = db.users.find(query_filter).sort("created_at", -1)
        users = list(users_cursor)
        
        # Convert to objects for template
        user_objects = []
        for user_doc in users:
            try:
                # Determine user category - default to Buyer if not Admin or Seller
                user_category = user_doc.get('category', 'Buyer')
                if user_category not in ['Admin', 'Seller']:
                    user_category = 'Buyer'
                
                # Create a simple object with required fields
                user_obj = type('obj', (object,), {
                    'id': str(user_doc.get('_id')),
                    'full_name': user_doc.get('full_name', 'Unknown'),
                    'email': user_doc.get('email', 'No email'),
                    'phone_number': user_doc.get('phone_number', 'No phone'),
                    'location': user_doc.get('location', 'No location'),
                    'category': user_category,
                    'created_at': user_doc.get('created_at', None),
                    'is_verified': user_doc.get('is_verified', False),
                    'is_active': user_doc.get('is_active', True)
                })
                user_objects.append(user_obj)
            except Exception as e:
                print(f"Error processing user: {e}")
                continue
        
        context = {
            'page_title': f'Users List - {role_filter.title() if role_filter != "all" else "All Users"}',
            'users': user_objects,
            'current_filter': role_filter,
            'total_count': len(user_objects)
        }
        
        return render(request, 'admin/admin_users_list.html', context)
        
    except Exception as e:
        messages.error(request, f'Error loading users: {str(e)}')
        return redirect('admin_dashboard')


def admin_products_list(request):
    """List all products for admin"""
    user_id = request.session.get('user_id')
    if not user_id:
        messages.error(request, 'Please login first')
        return redirect('login')
    
    user = User.objects(id=user_id).first()
    if not user or user.category != 'Admin':
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('landing')
    
    # Get filter parameters
    status_filter = request.GET.get('status', 'all')
    
    # Filter products based on status
    if status_filter == 'active':
        products = Item.objects(is_active=True, deleted_at=None).order_by('-created_at')
    elif status_filter == 'inactive':
        products = Item.objects(is_active=False).order_by('-created_at')
    else:
        products = Item.objects.order_by('-created_at')
    
    context = {
        'page_title': f'Products List - {status_filter.title() if status_filter != "all" else "All Products"}',
        'products': products,
        'current_filter': status_filter,
        'total_count': products.count()
    }
    
    return render(request, 'admin/admin_products_list.html', context)


def admin_categories_list(request):
    """List all categories for admin - redirect to existing manage categories"""
    user_id = request.session.get('user_id')
    if not user_id:
        messages.error(request, 'Please login first')
        return redirect('login')
    
    user = User.objects(id=user_id).first()
    if not user or user.category != 'Admin':
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('landing')
    
    return redirect('manage_categories')


def admin_units_list(request):
    """List all units for admin - redirect to existing manage units"""
    user_id = request.session.get('user_id')
    if not user_id:
        messages.error(request, 'Please login first')
        return redirect('login')
    
    user = User.objects(id=user_id).first()
    if not user or user.category != 'Admin':
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('landing')
    
    return redirect('manage_units')


def admin_delete_user(request, user_id):
    """Delete a user and cascade delete their products if they are a seller"""
    # Authentication check
    current_user_id = request.session.get('user_id')
    if not current_user_id:
        messages.error(request, 'Please login first')
        return redirect('login')
    
    current_user = User.objects(id=current_user_id).first()
    if not current_user or current_user.category != 'Admin':
        messages.error(request, 'Access denied. Only admins can delete users.')
        return redirect('landing')
    
    try:
        # Use raw MongoDB to delete user to avoid field mismatch issues
        from pymongo import MongoClient
        from bson import ObjectId
        
        client = MongoClient("mongodb+srv://marlon:Mongo2604@cluster0.8m2lu.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")
        db = client.nup
        
        # Get user details before deletion
        user_doc = db.users.find_one({"_id": ObjectId(user_id)})
        if not user_doc:
            messages.error(request, 'User not found.')
            return redirect('admin_users_list')
        
        user_name = user_doc.get('full_name', 'Unknown User')
        user_category = user_doc.get('category', 'Unknown')
        
        # Prevent admin from deleting themselves
        if str(user_doc.get('_id')) == str(current_user.id):
            messages.error(request, 'You cannot delete yourself!')
            return redirect('admin_users_list')
        
        # Prevent deletion of other admins (optional safety measure)
        if user_category == 'Admin':
            messages.error(request, 'Cannot delete other admin users for security reasons.')
            return redirect('admin_users_list')
        
        # If user is a seller, delete their products first
        if user_category == 'Seller':
            try:
                # Find and delete seller's products using MongoEngine
                seller_user = User.objects(id=user_id).first()
                if seller_user:
                    seller_products = Item.objects(seller=seller_user)
                    product_count = seller_products.count()
                    
                    # Delete all products by this seller
                    for product in seller_products:
                        product.delete()
                    
                    messages.info(request, f'Deleted {product_count} product(s) belonging to {user_name}.')
            except Exception as e:
                messages.warning(request, f'Warning: Could not delete some products: {str(e)}')
        
        # Delete user from database
        result = db.users.delete_one({"_id": ObjectId(user_id)})
        
        if result.deleted_count > 0:
            messages.success(request, f'User "{user_name}" ({user_category}) has been permanently deleted.')
        else:
            messages.error(request, 'Failed to delete user.')
            
    except Exception as e:
        messages.error(request, f'Error deleting user: {str(e)}')
    
    return redirect('admin_users_list')