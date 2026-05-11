from mongoengine import Document, IntField, StringField, DateTimeField
import datetime
import mongoengine as me
from datetime import datetime
from mongoengine.errors import ValidationError
from django.utils import timezone
from mongoengine import  CASCADE, Document, StringField, EmailField, DateTimeField, BooleanField, ListField, DictField, EmbeddedDocument, fields
from django.utils import timezone
from decimal import Decimal
from mongoengine import Document, fields
from django.utils import timezone
from mongoengine import Document, StringField, FloatField, IntField, DateTimeField, BooleanField, ReferenceField, ListField, DictField, ImageField

class User(Document):
    # Authentication fields
    username = fields.StringField(required=True, unique=True, max_length=50)
    email = fields.EmailField(required=True, unique=True)
    password = fields.StringField(required=True)
    
    # Personal information
    full_name = fields.StringField(required=True, max_length=100)
    phone_number = fields.StringField(required=True, max_length=20)
    gender = fields.StringField(required=True, choices=['M', 'F'])
    date_of_birth = fields.DateTimeField()
    
    # Location information
    location = fields.StringField(required=True, max_length=100)
    address = fields.StringField(max_length=255)
    District = fields.StringField(max_length=100)
    country = fields.StringField(max_length=100)
    Village = fields.StringField(max_length=20)
    
    # User role and status
    category = fields.StringField(required=True, choices=['Admin', 'Buyer', 'Seller'], default='Buyer')
    is_active = fields.BooleanField(default=True)
    is_verified = fields.BooleanField(default=False)
    email_verified = fields.BooleanField(default=False)
    phone_verified = fields.BooleanField(default=False)
    
    # Django admin required fields
    is_staff = fields.BooleanField(default=False)
    is_superuser = fields.BooleanField(default=False)
    
    # E-commerce specific fields
    profile_picture = fields.StringField()
    profile_pic = fields.StringField()  # Legacy field for backward compatibility
    bio = fields.StringField(max_length=500)
    
    # For sellers
    store_name = fields.StringField(max_length=100)
    store_description = fields.StringField(max_length=1000)
    business_registration_number = fields.StringField(max_length=50)
    
    # Payment and banking
    payment_methods = fields.ListField(fields.DictField())
    
    # Preferences
    preferred_language = fields.StringField(max_length=10, default='en')
    preferred_currency = fields.StringField(max_length=3, default='UGX')
    newsletter_subscription = fields.BooleanField(default=False)
    notifications_enabled = fields.BooleanField(default=True)
    
    # Security
    two_factor_enabled = fields.BooleanField(default=False)
    last_login = fields.DateTimeField()
    password_reset_token = fields.StringField()
    password_reset_expires = fields.DateTimeField()
    verification_token = fields.StringField()
    verification_token_expires = fields.DateTimeField()
    
    # Timestamps
    created_at = fields.DateTimeField(default=timezone.now)
    updated_at = fields.DateTimeField(default=timezone.now)
    deleted_at = fields.DateTimeField()
    
    # Additional tracking
    last_activity = fields.DateTimeField()
    login_count = fields.IntField(default=0)
    failed_login_attempts = fields.IntField(default=0)
    account_locked_until = fields.DateTimeField()
    
    meta = {
        'db_alias': 'default',
        'collection': 'users',
        'indexes': [
            'username',
            'email',
            'phone_number',
            'category',
            'created_at',
            {'fields': ['email', 'username'], 'unique': True}
        ]
    }
    
    def save(self, *args, **kwargs):
        """Override save to update the updated_at timestamp"""
        self.updated_at = timezone.now()
        return super(User, self).save(*args, **kwargs)
    
    # Django compatibility methods
    def get_username(self):
        """Return the username for this User."""
        return self.username
    
    def get_full_name(self):
        """Return the full name for the user."""
        return self.full_name
    
    def get_short_name(self):
        """Return the short name for the user."""
        return self.username
    
    def has_perm(self, perm, obj=None):
        """Does the user have a specific permission?"""
        return self.is_superuser
    
    def has_module_perms(self, app_label):
        """Does the user have permissions to view the app `app_label`?"""
        return self.is_superuser
    
    @property
    def is_anonymous(self):
        """Always return False. This is a way of comparing User objects to anonymous users."""
        return False
    
    @property
    def is_authenticated(self):
        """Always return True. This is a way to tell if the user has been authenticated."""
        return True
    
    @property
    def pk(self):
        """Return the primary key (id)"""
        return str(self.id)
    
    def __str__(self):
        return f"{self.username} - {self.full_name}"



class Category(Document):
    """Product categories"""
    name = fields.StringField(required=True, unique=True, max_length=100)
    slug = fields.StringField(required=True, unique=True, max_length=100)
    description = fields.StringField(max_length=500)
    icon = fields.StringField(max_length=50)  # FontAwesome icon class
    is_active = fields.BooleanField(default=True)
    created_at = fields.DateTimeField(default=timezone.now)
    
    meta = {
        'db_alias': 'default',
        'collection': 'categories',
        'indexes': ['name', 'slug']
    }
    
    def __str__(self):
        return self.name

class Unit(Document):
    """Measurement units"""
    name = fields.StringField(required=True, unique=True, max_length=50)
    abbreviation = fields.StringField(required=True, unique=True, max_length=10)
    is_active = fields.BooleanField(default=True)
    
    meta = {
        'db_alias': 'default',
        'collection': 'units',
        'indexes': ['name', 'abbreviation']
    }
    
    def __str__(self):
        return f"{self.name} ({self.abbreviation})"

class Item(Document):
    item_code = fields.StringField(required=True, unique=True, max_length=20)
    item_name = fields.StringField(required=True, max_length=200)
    category = fields.ReferenceField(Category, required=True)
    unit = fields.ReferenceField(Unit, required=True)
    description = fields.StringField(max_length=2000)
    
    # Seller information
    seller = fields.ReferenceField('User', required=True)
    store_name = fields.StringField(max_length=100)
    
    # Status and visibility
    is_active = fields.BooleanField(default=True)
    is_featured = fields.BooleanField(default=False)
    is_flash_deal = BooleanField(default=False)
    flash_deal_ends = DateTimeField()
    
    # SEO fields
    meta_title = fields.StringField(max_length=200)
    meta_description = fields.StringField(max_length=500)
    slug = fields.StringField(unique=True, max_length=250)
    
    # Timestamps
    created_at = fields.DateTimeField(default=timezone.now)
    updated_at = fields.DateTimeField(default=timezone.now)
    deleted_at = fields.DateTimeField()
    
    meta = {
        'db_alias': 'default',
        'collection': 'items',
        'indexes': [
            'item_code',
            'seller',
            'category',
            'is_active',
            'created_at',
            {'fields': ['item_name', 'category']}
        ]
    }
    
    def save(self, *args, **kwargs):
        """Auto-generate item code if not exists"""
        if not self.item_code:
            self.item_code = self.generate_item_code()
        self.updated_at = timezone.now()
        return super(Item, self).save(*args, **kwargs)
    
    @staticmethod
    def generate_item_code():
        """Generate unique item code in format WM-001"""
        last_item = Item.objects.order_by('-item_code').first()
        if last_item and last_item.item_code:
            try:
                last_number = int(last_item.item_code.split('-')[1])
                new_number = last_number + 1
            except (IndexError, ValueError):
                new_number = 1
        else:
            new_number = 1
        return f"WM-{new_number:03d}"
    
    def __str__(self):
        return f"{self.item_code} - {self.item_name}"

class ProductVariant(Document):
    """Product variants with pricing and inventory"""
    item = fields.ReferenceField(Item, required=True, reverse_delete_rule=CASCADE)
    variant_name = fields.StringField(required=True, max_length=200)
    sku = fields.StringField(unique=True, max_length=50)  # Stock Keeping Unit
    
    # Pricing
    price = fields.DecimalField(required=True, min_value=0, precision=2)
    old_price = fields.DecimalField(min_value=0, precision=2)
    cost_price = fields.DecimalField(required=True, min_value=0, precision=2)
    discount_percentage = fields.DecimalField(min_value=0, max_value=100, precision=2, default=0)
    
    # Inventory
    quantity = fields.IntField(required=True, default=0, min_value=0)
    low_stock_threshold = fields.IntField(default=10)
    
    # Images
    image = fields.StringField()  # Main image URL
    additional_images = fields.ListField(fields.StringField())
    
    # Variant attributes (e.g., size, color, weight)
    attributes = fields.DictField()
    
    # Status
    is_active = fields.BooleanField(default=True)
    is_default = fields.BooleanField(default=False)  # Default variant to display
    
    # Statistics
    views_count = fields.IntField(default=0)
    orders_count = fields.IntField(default=0)
    
    # Timestamps
    created_at = fields.DateTimeField(default=timezone.now)
    updated_at = fields.DateTimeField(default=timezone.now)
    
    meta = {
        'db_alias': 'default',
        'collection': 'product_variants',
        'indexes': [
            'item',
            'sku',
            'is_active',
            {'fields': ['item', 'is_default']}
        ]
    }
    
    def save(self, *args, **kwargs):
        """Calculate discount and generate SKU"""
        # Calculate discount percentage
        if self.old_price and self.price and self.old_price > self.price:
            discount = ((self.old_price - self.price) / self.old_price) * 100
            self.discount_percentage = round(Decimal(discount), 2)
        else:
            self.discount_percentage = Decimal('0.00')
        
        # Generate SKU if not exists
        if not self.sku:
            self.sku = self.generate_sku()
        
        self.updated_at = timezone.now()
        return super(ProductVariant, self).save(*args, **kwargs)
    
    def generate_sku(self):
        """Generate unique SKU"""
        import uuid
        return f"{self.item.item_code}-{str(uuid.uuid4())[:8].upper()}"
    
    @property
    def is_low_stock(self):
        """Check if variant is low on stock"""
        return self.quantity <= self.low_stock_threshold
    
    @property
    def is_in_stock(self):
        """Check if variant is in stock"""
        return self.quantity > 0
    
    def __str__(self):
        return f"{self.item.item_name} - {self.variant_name}"

class ProductReview(Document):
    """Product reviews and ratings"""
    product_variant = fields.ReferenceField(ProductVariant, required=True)
    user = fields.ReferenceField('User', required=True)
    rating = fields.IntField(required=True, min_value=1, max_value=5)
    review = fields.StringField(max_length=1000)
    is_verified_purchase = fields.BooleanField(default=False)
    is_approved = fields.BooleanField(default=False)
    created_at = fields.DateTimeField(default=timezone.now)
    
    meta = {
        'db_alias': 'default',
        'collection': 'product_reviews',
        'indexes': ['product_variant', 'user', 'created_at']
    }

class MongoAnonymousUser:
    id = None
    username = ''
    is_authenticated = False
    is_anonymous = True
    is_active = False
    category = None
    
    def __str__(self):
        return 'AnonymousUser'
    
    def __eq__(self, other):
        return isinstance(other, self.__class__)
    
    def __hash__(self):
        return 1
    
    def save(self):
        raise NotImplementedError("MongoDB anonymous users cannot be saved.")
    
    def delete(self):
        raise NotImplementedError("MongoDB anonymous users cannot be deleted.")


class Cart(Document):
    """Shopping cart for users"""
    user = ReferenceField('User', required=True)
    variant = ReferenceField('ProductVariant', required=True)
    quantity = IntField(required=True, min_value=1, default=1)
    added_at = DateTimeField(default=timezone.now)
    
    meta = {
        'db_alias': 'default',
        'collection': 'carts',
        'indexes': ['user', 'variant']
    }
    
    @property
    def subtotal(self):
        """Calculate subtotal for this cart item"""
        return self.variant.price * self.quantity
    
    def __str__(self):
        return f"{self.user.username} - {self.variant.variant_name}"


class ProductImage(Document):
    """Product images - multiple images per product"""
    item = ReferenceField('Item', required=True)
    image_url = StringField(required=True)
    is_primary = BooleanField(default=False)
    display_order = IntField(default=0)
    uploaded_at = DateTimeField(default=timezone.now)
    
    meta = {
        'db_alias': 'default',
        'collection': 'product_images',
        'indexes': ['item', 'is_primary']
    }


