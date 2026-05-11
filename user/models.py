from datetime import date, timedelta
from django.db import models
from django.contrib.auth.models import User
from django.forms import ValidationError
from django.shortcuts import render
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.core.validators import EmailValidator
from django.core.validators import RegexValidator

CATEGORY_USER = (
    ('Partisan', 'Partisan'),
    ('Incognito', 'Incognito'),

)

class Region(models.Model):
    region_name = models.CharField(max_length=100, null=True)
    date_added = models.DateTimeField(default=timezone.now)
    added_by = models.ForeignKey(get_user_model(), on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f'{self.region_name}'


class District(models.Model):
    district_name = models.CharField(max_length=100, null=True)
    region = models.ForeignKey(Region, on_delete=models.CASCADE)
    date_added = models.DateTimeField(default=timezone.now)
    added_by = models.ForeignKey(get_user_model(), on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f'{self.district_name}'

class County(models.Model):
    county_name = models.CharField(max_length=100, null=True)
    district = models.ForeignKey(District, on_delete=models.CASCADE)
    region = models.ForeignKey(Region, on_delete=models.CASCADE)
    date_added = models.DateTimeField(default=timezone.now)
    added_by = models.ForeignKey(get_user_model(), on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f'{self.county_name}'

class Village(models.Model):
    village_name = models.CharField(max_length=100, null=True)
    district = models.ForeignKey(District, on_delete=models.CASCADE)
    region = models.ForeignKey(Region, on_delete=models.CASCADE)
    county = models.ForeignKey(County, on_delete=models.CASCADE)
    date_added = models.DateTimeField(default=timezone.now)
    added_by = models.ForeignKey(get_user_model(), on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f'{self.village_name}'

class Polling(models.Model):
    polling_name = models.CharField(max_length=100, null=True)
    district = models.ForeignKey(District, on_delete=models.CASCADE)
    region = models.ForeignKey(Region, on_delete=models.CASCADE)
    county = models.ForeignKey(County, on_delete=models.CASCADE)
    village = models.ForeignKey(Village, on_delete=models.CASCADE)
    date_added = models.DateTimeField(default=timezone.now)
    added_by = models.ForeignKey(get_user_model(), on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f'{self.polling_name}'

class Ethnicity(models.Model):
    ethnicity_name = models.CharField(max_length=100, null=True)
    date_added = models.DateTimeField(default=timezone.now)
    added_by = models.ForeignKey(get_user_model(), on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f'{self.ethnicity_name}'

class Role(models.Model):
    role_name = models.CharField(max_length=100, null=True)
    date_added = models.DateTimeField(default=timezone.now)
    added_by = models.ForeignKey(get_user_model(), on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f'{self.role_name}'


class Profile(models.Model):

    staff = models.OneToOneField(User, on_delete=models.CASCADE, null=True)
    full_names = models.CharField(max_length=100, null=True)
    category = models.CharField(
        max_length=100, 
        choices=CATEGORY_USER, 
        null=True, 
        default='user'
    )
    

    email_address = models.EmailField(
        max_length=254, 
        unique=True, 
        validators=[EmailValidator()]
    )
    phone_number = models.CharField(
        max_length=20, 
        validators=[
            RegexValidator(
                regex=r'^[\+]\d{1,3}[\s-]?\d{10,13}$',
                message="Invalid phone number format"
            )
        ]
    )
    country_code = models.CharField(max_length=5)
    WhatsApp_No = models.CharField(
        max_length=200, 
        null=True, 
        default='0000000000'
    )
    

    gender = models.CharField(
        max_length=10, 
        choices=[
            ('Male', 'Male'),
            ('Female', 'Female'),
            ('Other', 'Other')
        ]
    )
    date_of_birth = models.DateField(default=timezone.now)
    

    region = models.ForeignKey(
        'Region', 
        on_delete=models.SET_NULL, 
        null=True, 
        related_name='profile_region'
    )
    district = models.ForeignKey(
        'District', 
        on_delete=models.SET_NULL, 
        null=True,
        related_name='profile_district'
    )
    county = models.ForeignKey(
        'County', 
        on_delete=models.SET_NULL, 
        null=True,
        related_name='profile_county'
    )
    village = models.ForeignKey(
        'Village', 
        on_delete=models.SET_NULL, 
        null=True,
        related_name='profile_village'
    )
    polling = models.ForeignKey(
        'Polling', 
        on_delete=models.SET_NULL, 
        null=True,
        related_name='profile_polling'
    )
    
 
    ethnicity = models.ForeignKey(
        'Ethnicity', 
        on_delete=models.SET_NULL, 
        null=True,
        related_name='profile_ethnicity'
    )
    role = models.ForeignKey(
        'Role', 
        on_delete=models.SET_NULL, 
        null=True,
        related_name='profile_role'
    )
    

    account_status = models.CharField(
        max_length=20,
        choices=[
            ('Active', 'Active'),
            ('Inactive', 'Inactive'),
            ('Suspended', 'Suspended')
        ],
        default="Inactive"
    )
    last_login_date = models.DateTimeField(default=timezone.now)
    last_message_check = models.DateTimeField(default=timezone.now)
    failed_login_attempts = models.IntegerField(default=0)
    is_account_locked = models.BooleanField(default=False)
    

    image = models.ImageField(
        default='avatar.jpg', 
        upload_to='profile_images',
        null=True,
        blank=True
    )
    nin_app = models.ImageField(
        default='avatar.jpg', 
        upload_to='profile_images',
        null=True,
        blank=True
    )

    class Meta:
        ordering = ['full_names']
        
    def __str__(self):
        return f'{self.full_names}'
    
    def save(self, *args, **kwargs):
        if self.district and self.district.region != self.region:
            raise ValidationError("District must belong to the selected region")
        if self.county and (self.county.district != self.district or self.county.region != self.region):
            raise ValidationError("County must belong to the selected district and region")
        if self.village and (self.village.county != self.county or self.village.district != self.district or self.village.region != self.region):
            raise ValidationError("Village must belong to the selected county, district, and region")
        if self.polling and (self.polling.village != self.village or self.polling.county != self.county or self.polling.district != self.district or self.polling.region != self.region):
            raise ValidationError("Polling station must belong to the selected village, county, district, and region")
        super().save(*args, **kwargs)
    
    def lock_account(self):
        self.is_account_locked = True
        self.save()
        
    def reset_failed_attempts(self):
        self.failed_login_attempts = 0
        self.save()
        
    def unlock_account(self):
        self.is_account_locked = False
        self.failed_login_attempts = 0
        self.save()
        
    def get_full_address(self):
        return f"{self.village}, {self.county}, {self.district}, {self.region}"
    
    @property
    def age(self):
        today = date.today()
        age = today.year - self.date_of_birth.year - ((today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day))
        return age

class CarouselImage(models.Model):
    image = models.ImageField(upload_to='carousel_images/')
    alt_text = models.CharField(max_length=255)

    def __str__(self):
        return self.alt_text

class Event(models.Model):
    title = models.CharField(max_length=255)
    date = models.DateField()
    description = models.TextField()
    image = models.ImageField(upload_to='events/')

    def __str__(self):
        return self.title



class Message(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    message = models.TextField()
    stampdate = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Message from {self.user.username} on {self.stampdate}'



def one_year_from_now():
    return timezone.now() + timedelta(days=365)

class ActivatedMembers(models.Model):
    member = models.OneToOneField(Profile, on_delete=models.CASCADE)
    cardNo = models.CharField(max_length=20, unique=True)
    date_activated = models.DateTimeField(default=timezone.now)
    expiry_date = models.DateTimeField(default=one_year_from_now)  # Use the function here

    def __str__(self):
        return f'{self.member.full_names} - {self.cardNo}'

    def is_expired(self):
        return timezone.now() > self.expiry_date

def censored_members_view(request):
    activated_members = ActivatedMembers.objects.select_related('member').all()  # Use select_related for efficient querying

    context = {
        'activated_members': activated_members,
    }
    return render(request, 'executive/censored_members.html', context)

def deactivate_expired_accounts():
    expired_members = ActivatedMembers.objects.filter(expiry_date__lt=timezone.now())
    for member in expired_members:
        member.delete()

User = get_user_model()
def all_profiles_view(request):
    users = User.objects.select_related('profile').all()
    
    context = {
        'users': users
    }
    return render(request, 'user/all_profiles.html', context)


from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.contrib import messages
from .models import Profile, Role
from django.core.paginator import Paginator

# @login_required
def profile_list(request):
    # Get search parameters
    search_query = request.GET.get('search', '')
    
    # Base queryset
    profiles = Profile.objects.select_related(
        'region', 
        'ethnicity', 
        'role'
    ).all()
    
    # Apply search if query exists
    if search_query:
        profiles = profiles.filter(
            Q(full_names__icontains=search_query) |
            Q(email_address__icontains=search_query) |
            Q(phone_number__icontains=search_query) |
            Q(region__name__icontains=search_query) |
            Q(ethnicity__name__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(profiles, 10)  # Show 10 profiles per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Handle role assignment
    if request.method == 'POST':
        profile_id = request.POST.get('profile_id')
        role_id = request.POST.get('role_id')
        
        try:
            profile = Profile.objects.get(id=profile_id)
            role = Role.objects.get(id=role_id)
            profile.role = role
            profile.save()
            messages.success(request, f'Role successfully assigned to {profile.full_names}')
        except Exception as e:
            messages.error(request, 'Error assigning role. Please try again.')
    
    # Get all roles for the dropdown
    roles = Role.objects.all()
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'roles': roles,
        'title': 'Profile Management'
    }
    
    return render(request, 'user/profile_list.html', context)

# @login_required
def delete_profile(request, profile_id):
    try:
        profile = Profile.objects.get(id=profile_id)
        user = profile.staff
        profile.delete()
        if user:
            user.delete()
        messages.success(request, 'Profile successfully deleted')
    except Exception as e:
        messages.error(request, 'Error deleting profile')
    
    return redirect('profile_list')


class FailedLoginAttempt(models.Model):
    username = models.CharField(max_length=255)
    password = models.CharField(max_length=255, default="NONE") 
    ip_address = models.GenericIPAddressField()
    attempt_time = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.username} - {self.ip_address} - {self.attempt_time}"

class News(models.Model):
    title = models.CharField(max_length=255)
    image = models.ImageField(upload_to='news_images')
    category = models.CharField(max_length=50)
    date = models.DateField()
    views = models.PositiveIntegerField(default=0)
    def __str__(self): return self.title