from django import forms
from django.contrib.auth.hashers import make_password
from .mongo_models import *
import re
from django.contrib.auth.hashers import check_password
from django.utils import timezone
from datetime import timedelta


class UserLoginForm(forms.Form):
    username_or_email = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Username or Email'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password'
        })
    )
    remember_me = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    def clean(self):
        cleaned_data = super().clean()
        username_or_email = cleaned_data.get('username_or_email')
        password = cleaned_data.get('password')
        
        if username_or_email and password:
            # Try to find user by username or email
            user = User.objects(username=username_or_email).first()
            if not user:
                user = User.objects(email=username_or_email).first()
            
            if not user:
                raise forms.ValidationError('Invalid username/email or password')
            
            # Check password
            if not check_password(password, user.password):
                # Increment failed login attempts
                user.failed_login_attempts += 1
                if user.failed_login_attempts >= 5:
                    from django.utils import timezone
                    from datetime import timedelta
                    user.account_locked_until = timezone.now() + timedelta(minutes=30)
                    user.save()
                    raise forms.ValidationError('Account locked due to multiple failed login attempts. Please try again in 30 minutes.')
                user.save()
                raise forms.ValidationError('Invalid username/email or password')
            
            # Check if account is locked
            if user.account_locked_until:
                from django.utils import timezone
                if timezone.now() < user.account_locked_until:
                    raise forms.ValidationError('Account is temporarily locked. Please try again later.')
                else:
                    # Unlock account
                    user.account_locked_until = None
                    user.failed_login_attempts = 0
                    user.save()
            
            # Check if account is active
            if not user.is_active:
                raise forms.ValidationError('Your account has been deactivated. Please contact support.')
            
            # Store user object for later use
            self.user = user
        
        return cleaned_data

class UserRegistrationForm(forms.Form):
    # Authentication
    username = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Choose a username'
        })
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'your.email@example.com'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Create a strong password'
        })
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm your password'
        })
    )
    
    # Personal Information
    full_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Full Name'
        })
    )
    
    # ADD PROFILE PICTURE FIELD
    profile_picture = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*'
        })
    )
    
    phone_number = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '+256 700 000 000'
        })
    )
    gender = forms.ChoiceField(
        choices=[('', 'Select Gender'), ('M', 'Male'), ('F', 'Female')],
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    date_of_birth = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    
    # Location
    location = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'City/Town'
        })
    )
    address = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Street Address'
        })
    )
    District = forms.CharField(
        required=False,
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'District'
        })
    )
    Village = forms.CharField(
        required=False,
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Village'
        })
    )
    country = forms.CharField(
        initial='Uganda',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Country'
        })
    )
    
    # Terms acceptance
    accept_terms = forms.BooleanField(
        required=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects(username=username).first():
            raise forms.ValidationError('Username already exists')
        if not re.match(r'^[a-zA-Z0-9_]+$', username):
            raise forms.ValidationError('Username can only contain letters, numbers and underscores')
        return username
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects(email=email).first():
            raise forms.ValidationError('Email already registered')
        return email
    
    def clean_phone_number(self):
        phone = self.cleaned_data.get('phone_number')
        # Remove spaces and validate format
        phone = phone.replace(' ', '')
        if not re.match(r'^\+?[0-9]{10,15}$', phone):
            raise forms.ValidationError('Enter a valid phone number')
        return phone
    
    def clean_profile_picture(self):
        picture = self.cleaned_data.get('profile_picture')
        if picture:
            # Validate file size (max 5MB)
            if picture.size > 5 * 1024 * 1024:
                raise forms.ValidationError('Image file too large ( > 5MB )')
            # Validate file type
            if not picture.content_type.startswith('image/'):
                raise forms.ValidationError('File must be an image')
        return picture
    
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        
        if password and confirm_password:
            if password != confirm_password:
                raise forms.ValidationError('Passwords do not match')
            if len(password) < 8:
                raise forms.ValidationError('Password must be at least 8 characters long')
        
        return cleaned_data
    
    def save(self, profile_picture_url=None):
        user = User(
            username=self.cleaned_data['username'],
            email=self.cleaned_data['email'],
            password=make_password(self.cleaned_data['password']),
            full_name=self.cleaned_data['full_name'],
            phone_number=self.cleaned_data['phone_number'],
            gender=self.cleaned_data['gender'],
            date_of_birth=self.cleaned_data.get('date_of_birth'),
            location=self.cleaned_data['location'],
            address=self.cleaned_data.get('address'),
            District=self.cleaned_data.get('District'),
            Village=self.cleaned_data.get('Village'),
            country=self.cleaned_data['country'],
            category='Buyer',  # Default category
            profile_picture=profile_picture_url  # Add profile picture URL
        )
        user.save()
        return user


class UpgradeToSellerForm(forms.Form):
    store_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Your Store Name'
        })
    )
    store_description = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'placeholder': 'Describe your store and what you sell...',
            'rows': 4
        })
    )
    business_registration_number = forms.CharField(
        required=False,
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Business Registration Number (Optional)'
        })
    )
    
    def clean_store_name(self):
        store_name = self.cleaned_data.get('store_name')
        if User.objects(store_name=store_name).first():
            raise forms.ValidationError('Store name already taken')
        return store_name



class ItemForm(forms.Form):
    """Form for creating/editing items"""
    item_name = forms.CharField(
        max_length=200,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter item name (e.g., Hybrid Maize Seeds)'
        })
    )
    
    category = forms.ChoiceField(
        required=True,
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    
    unit = forms.ChoiceField(
        required=True,
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    
    description = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'Enter detailed description of the item (features, benefits, usage, etc.)'
        })
    )
    
    is_featured = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        })
    )
    
    meta_title = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'SEO title (optional)'
        })
    )
    
    meta_description = forms.CharField(
        max_length=500,
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 2,
            'placeholder': 'SEO description (optional)'
        })
    )
    
    def __init__(self, *args, **kwargs):
        super(ItemForm, self).__init__(*args, **kwargs)
        # Populate category choices
        categories = Category.objects(is_active=True).order_by('name')
        self.fields['category'].choices = [('', '-- Select Category --')] + [
            (str(cat.id), cat.name) for cat in categories
        ]
        
        # Populate unit choices
        units = Unit.objects(is_active=True).order_by('name')
        self.fields['unit'].choices = [('', '-- Select Unit --')] + [
            (str(unit.id), f"{unit.name} ({unit.abbreviation})") for unit in units
        ]

class ProductVariantForm(forms.Form):
    """Form for creating/editing product variants"""
    variant_name = forms.CharField(
        max_length=200,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g, Specific item name '
        })
    )
    
    price = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        required=True,
        min_value=0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Selling price',
            'step': '0.01',
            'id': 'id_price'
        })
    )
    
    old_price = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        required=False,
        min_value=0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Original price (for discount)',
            'step': '0.01',
            'id': 'id_old_price'
        })
    )
    
    cost_price = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        required=True,
        min_value=0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Your cost price',
            'step': '0.01'
        })
    )
    
    quantity = forms.IntegerField(
        required=True,
        min_value=0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Available quantity'
        })
    )
    
    low_stock_threshold = forms.IntegerField(
        required=False,
        initial=10,
        min_value=0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Low stock alert threshold',
            'value': '10'
        })
    )
    
    image = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*',
            'id': 'id_image'
        })
    )
    
    is_default = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        }),
        help_text='Set as default variant to display'
    )
    
    # Optional variant attributes
    size = forms.CharField(
        max_length=50,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Size (optional) - e.g., Small, Medium, Large'
        })
    )
    
    color = forms.CharField(
        max_length=50,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Color (optional) - e.g., Red, Blue, Green'
        })
    )
    
    weight = forms.CharField(
        max_length=50,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Weight (optional) - e.g., 5kg, 500g'
        })
    )
    
    def clean(self):
        cleaned_data = super().clean()
        price = cleaned_data.get('price')
        old_price = cleaned_data.get('old_price')
        cost_price = cleaned_data.get('cost_price')
        
        # Validate old_price is greater than price
        if old_price and price and old_price <= price:
            raise forms.ValidationError(
                "Old price must be greater than current price to show discount."
            )
        
        # Warn if selling below cost
        if cost_price and price and price < cost_price:
            self.add_error('price', 
                'Warning: Selling price is lower than cost price. You will make a loss.'
            )
        
        return cleaned_data

class CategoryForm(forms.Form):
    """Form for managing categories"""
    name = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Category name (e.g., Seeds, Vegetables, Fruits)'
        })
    )
    
    description = forms.CharField(
        max_length=500,
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Category description'
        })
    )
    
    icon = forms.CharField(
        max_length=50,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'FontAwesome icon class (e.g., fa-seedling, fa-carrot)'
        })
    )
    
    def clean_name(self):
        """Validate category name uniqueness"""
        name = self.cleaned_data.get('name')
        if name:
            # Check if category already exists
            existing = Category.objects(name__iexact=name).first()
            if existing:
                raise forms.ValidationError(
                    f'Category "{name}" already exists. Please choose a different name.'
                )
        return name

class UnitForm(forms.Form):
    """Form for managing units"""
    name = forms.CharField(
        max_length=50,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Unit name (e.g., Kilogram, Liter, Piece)'
        })
    )
    
    abbreviation = forms.CharField(
        max_length=10,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Abbreviation (e.g., kg, L, pcs)'
        })
    )
    
    def clean_name(self):
        """Validate unit name uniqueness"""
        name = self.cleaned_data.get('name')
        if name:
            existing = Unit.objects(name__iexact=name).first()
            if existing:
                raise forms.ValidationError(
                    f'Unit "{name}" already exists. Please choose a different name.'
                )
        return name
    
    def clean_abbreviation(self):
        """Validate abbreviation uniqueness"""
        abbreviation = self.cleaned_data.get('abbreviation')
        if abbreviation:
            existing = Unit.objects(abbreviation__iexact=abbreviation).first()
            if existing:
                raise forms.ValidationError(
                    f'Abbreviation "{abbreviation}" already exists. Please use a different one.'
                )
        return abbreviation

class ProductSearchForm(forms.Form):
    """Form for searching products"""
    q = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search products...'
        })
    )
    
    category = forms.ChoiceField(
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    
    min_price = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        required=False,
        min_value=0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Min price'
        })
    )
    
    max_price = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        required=False,
        min_value=0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Max price'
        })
    )
    
    in_stock_only = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={
            'class': 'form-check-input'
        }),
        label='In Stock Only'
    )
    
    def __init__(self, *args, **kwargs):
        super(ProductSearchForm, self).__init__(*args, **kwargs)
        # Populate category choices
        categories = Category.objects(is_active=True).order_by('name')
        self.fields['category'].choices = [('', 'All Categories')] + [
            (str(cat.id), cat.name) for cat in categories
        ]

class BulkPriceUpdateForm(forms.Form):
    """Form for bulk price updates"""
    update_type = forms.ChoiceField(
        choices=[
            ('percentage', 'Percentage Increase/Decrease'),
            ('fixed', 'Fixed Amount Increase/Decrease')
        ],
        widget=forms.RadioSelect(attrs={
            'class': 'form-check-input'
        })
    )
    
    amount = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        required=True,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter amount or percentage'
        })
    )
    
    apply_to = forms.ChoiceField(
        choices=[
            ('all', 'All Products'),
            ('category', 'Specific Category'),
            ('selected', 'Selected Products')
        ],
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    
    category = forms.ChoiceField(
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    
    def __init__(self, *args, **kwargs):
        super(BulkPriceUpdateForm, self).__init__(*args, **kwargs)
        categories = Category.objects(is_active=True).order_by('name')
        self.fields['category'].choices = [('', 'Select Category')] + [
            (str(cat.id), cat.name) for cat in categories
        ]

class StockUpdateForm(forms.Form):
    """Form for quick stock updates"""
    quantity = forms.IntegerField(
        required=True,
        min_value=0,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'New quantity'
        })
    )
    
    update_type = forms.ChoiceField(
        choices=[
            ('set', 'Set To'),
            ('add', 'Add'),
            ('subtract', 'Subtract')
        ],
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    
    note = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Note (optional) - e.g., Received new stock, Sold at market'
        })
    )

class AddToCartForm(forms.Form):
    variant_id = forms.CharField(widget=forms.HiddenInput())
    quantity = forms.IntegerField(
        min_value=1,
        initial=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control quantity-input',
            'min': '1'
        })
    )

class ProductPromotionForm(forms.Form):
    """Form for sellers to mark products as flash deals or featured"""
    is_flash_deal = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    flash_deal_ends = forms.DateTimeField(
        required=False,
        widget=forms.DateTimeInput(attrs={
            'class': 'form-control',
            'type': 'datetime-local'
        })
    )
    is_featured = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )