from pyexpat.errors import messages
import random
import string
from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import authenticate, login
from .models import Profile, CATEGORY_USER
from .models import *
from .forms import CreateUserProfileForm  
from .forms import *
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth import logout as auth_logout
from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.models import User
from .models import Profile
from .forms import CustomAuthenticationForm
from django_ratelimit.decorators import ratelimit
from django_ratelimit.core import get_usage
import logging
from django.db.models import Q
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.db import transaction
from django.contrib import messages

logger = logging.getLogger(__name__)

def site_mgt(request):
    return render(request, 'geo/site.html')

def message_list(request):
    messages = Message.objects.all().order_by('-stampdate')  
    return render(request, 'geo/message_list.html', {'messages': messages})

def geo_board(request):
    images = CarouselImage.objects.all()
    return render(request, 'geo/dashboard.html', {'images': images})

def carousel_view(request):
    images = CarouselImage.objects.all()
    return render(request, 'executive/carol.html', {'images': images})

def carousel_image_list(request):
    images = CarouselImage.objects.all()
    return render(request, 'executive/carousel_image_list.html', {'images': images})

def edit_carousel_image(request, pk):
    image = get_object_or_404(CarouselImage, pk=pk)
    
    if request.method == 'POST':
        form = CarouselImageForm(request.POST, request.FILES, instance=image)
        if form.is_valid():
            form.save()
            return redirect('carousel_image_list')
    else:
        form = CarouselImageForm(instance=image)
    
    return render(request, 'executive/edit_carousel_image.html', {'form': form, 'image': image})

def event_list(request):
    events = Event.objects.all()
    return render(request, 'executive/event_list.html', {'events': events})


def event_edit(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES, instance=event)
        if form.is_valid():
            form.save()
            return redirect('event_list')  
    else:
        form = EventForm(instance=event)
    return render(request, 'executive/event_edit.html', {'form': form, 'event': event})

def event_delete(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if request.method == 'POST':
        event.delete()
        return redirect('event_list') 
    return render(request, 'executive/event_delete.html', {'event': event})

def ethnicity_list(request):
    ethnicities = Ethnicity.objects.all()

    if request.method == 'POST':
        form = EthnicityForm(request.POST)
        if form.is_valid():
            form.instance.added_by = request.user 
            form.save()
            return redirect('ethnicity_list') 
    else:
        form = EthnicityForm()

    return render(request, 'geo/ethnicity_list.html', {
        'ethnicities': ethnicities,
        'form': form
    })

def ethnicity_delete(request, pk):
    ethnicity = get_object_or_404(Ethnicity, pk=pk)
    ethnicity.delete()
    return redirect('ethnicity_list')

def region_list(request):
    regions = Region.objects.all()
    
    if request.method == 'POST':
        form = RegionForm(request.POST)
        if form.is_valid():
            form.instance.added_by = request.user  # Set the user who added the region
            form.save()
            return redirect('region_list')  # Redirect to the same page after adding a region
    else:
        form = RegionForm()

    return render(request, 'geo/region_list.html', {'regions': regions, 'form': form})

def district_list(request):
    districts = District.objects.all()
    regions = Region.objects.all() 

    if request.method == 'POST':
        form = DistrictForm(request.POST)
        if form.is_valid():
            form.instance.added_by = request.user 
            form.save()
            return redirect('district_list')  
    else:
        form = DistrictForm()

    return render(request, 'geo/district_list.html', {'districts': districts, 'form': form, 'regions': regions})

def district_delete(request, pk):
    district = get_object_or_404(District, pk=pk)
    district.delete()
    return redirect('district_list')

def county_list(request):
    counties = County.objects.all()
    districts = District.objects.all()  
    regions = Region.objects.all() 

    if request.method == 'POST':
        form = CountyForm(request.POST)
        if form.is_valid():
            form.instance.added_by = request.user  
            form.save()
            return redirect('county_list')  
    else:
        form = CountyForm()
    
    context = {
        'counties': counties,
        'form': form,
        'districts': districts,
        'regions': regions
    }

    return render(request, 'geo/county_list.html', context)

def county_delete(request, pk):
    county = get_object_or_404(County, pk=pk)
    
    county.delete()
    return redirect('county_list')

def village_list(request):
    villages = Village.objects.all()
    districts = District.objects.all()  
    regions = Region.objects.all()      
    counties = County.objects.all()    

    if request.method == 'POST':
        form = VillageForm(request.POST)
        if form.is_valid():
            form.instance.added_by = request.user 
            form.save()
            return redirect('village_list')  
    else:
        form = VillageForm()

    return render(request, 'geo/village_list.html', {
        'villages': villages,
        'form': form,
        'districts': districts,
        'regions': regions,
        'counties': counties
    })

def village_delete(request, pk):
    village = get_object_or_404(Village, pk=pk)
    village.delete()
    return redirect('village_list')

def polling_list(request):
    pollings = Polling.objects.all()
    districts = District.objects.all()  
    regions = Region.objects.all()      
    counties = County.objects.all()     
    villages = Village.objects.all()     

    if request.method == 'POST':
        form = PollingForm(request.POST)
        if form.is_valid():
            form.instance.added_by = request.user 
            form.save()
            return redirect('polling_list') 
    else:
        form = PollingForm()

    return render(request, 'geo/polling_list.html', {
        'pollings': pollings,
        'form': form,
        'districts': districts,
        'regions': regions,
        'counties': counties,
        'villages': villages
    })

def polling_delete(request, pk):
    polling = get_object_or_404(Polling, pk=pk)
    polling.delete()
    return redirect('polling_list')

def get_districts(request):
    try:
        region_id = request.GET.get('region_id')
        if not region_id:
            return JsonResponse({'error': 'Region ID is required'})
            
        districts = District.objects.filter(region_id=region_id).values('id', 'district_name')
        
        options_html = '<option value="">Select District</option>'
        for district in districts:
            options_html += f'<option value="{district["id"]}">{district["district_name"]}</option>'
            
        return JsonResponse({'html': options_html})
    except Exception as e:
        return JsonResponse({'error': str(e)})

def get_counties(request):
    try:
        district_id = request.GET.get('district_id')
        if not district_id:
            return JsonResponse({'error': 'District ID is required'})
            
        counties = County.objects.filter(district_id=district_id).values('id', 'county_name')  # Adjust field name if different
        
        options_html = '<option value="">Select County</option>'
        for county in counties:
            options_html += f'<option value="{county["id"]}">{county["county_name"]}</option>'
            
        return JsonResponse({'html': options_html})
    except Exception as e:
        return JsonResponse({'error': str(e)})

def get_villages(request):
    try:
        county_id = request.GET.get('county_id')
        if not county_id:
            return JsonResponse({'error': 'County ID is required'})
            
        villages = Village.objects.filter(county_id=county_id).values('id', 'village_name')  
        options_html = '<option value="">Select Village</option>'
        for village in villages:
            options_html += f'<option value="{village["id"]}">{village["village_name"]}</option>'
            
        return JsonResponse({'html': options_html})
    except Exception as e:
        return JsonResponse({'error': str(e)})

def get_polling_stations(request):
    try:
        village_id = request.GET.get('village_id')
        if not village_id:
            return JsonResponse({'error': 'Village ID is required'})
            
        polling_stations = Polling.objects.filter(village_id=village_id).values('id', 'polling_name') 
        
        options_html = '<option value="">Select Polling Station</option>'
        for station in polling_stations:
            options_html += f'<option value="{station["id"]}">{station["polling_name"]}</option>'
            
        return JsonResponse({'html': options_html})
    except Exception as e:
        return JsonResponse({'error': str(e)})



@ratelimit(key='ip', rate='5/m', method=['GET', 'POST'], block=True)
def user_login(request):
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        username = request.POST.get('username')
        password = request.POST.get('password')

        usage = get_usage(request, group='login', key='ip', rate='5/m')
        if usage['should_limit']:
            messages.error(request, 'Too many login attempts. Please try again later.')
            return render(request, 'user/login.html', {'form': form})

        user = authenticate(request, username=username, password=password)

        if user is not None and user.is_active:
            profile = get_object_or_404(Profile, staff=user)

            if profile.is_account_locked:
                messages.error(request, 'Your account is locked due to multiple failed login attempts. Please contact an administrator.')
                return render(request, 'user/login.html', {'form': form})

            profile.reset_failed_attempts()
            login(request, user)

            if profile.role is None:
                return redirect('default_dashboard')  

            role_redirect_map = {
                'President': 'president_dashboard',
                'Vice President': 'vice_president_dashboard',
                'Secretary General': 'secretary_general_dashboard',
                'Spokes Person': 'spokes_person_dashboard',
                'Member': 'member_dashboard',
                'Treasurer': 'treasurer_dashboard',
            }

            role_name = profile.role.role_name
            if role_name in role_redirect_map:
                return redirect(role_redirect_map[role_name])
            else:

                return redirect('role_dashboard')  

        else:

            profile = Profile.objects.filter(staff__username=username).first()
            if profile:
                profile.failed_login_attempts += 1
                if profile.failed_login_attempts >= 3:
                    profile.lock_account()
                    messages.error(request, 'Your account is now locked due to multiple failed login attempts. Please contact an administrator.')
                else:
                    remaining_attempts = 3 - profile.failed_login_attempts
                    messages.warning(request, f'Invalid password. You have {remaining_attempts} more attempt(s) before your account gets locked.')
                profile.save()
            else:
                messages.error(request, 'Invalid username or password.')

            FailedLoginAttempt.objects.create(
                username=username,
                ip_address=request.META.get('REMOTE_ADDR')
            )
    else:
        form = CustomAuthenticationForm()

    return render(request, 'user/login.html', {'form': form}) 

def default_dashboard(request):
    return render(request, 'user/default_dashboard.html')

def president_dashboard(request):
    return render(request, 'executive/president_dashboard.html')

def member_card(request):
    return render(request, 'executive/card.html')


def generate_card_number():
    prefix = "NUP"
    number = ''.join(random.choices(string.digits, k=6))  
    return f"{prefix}{number}"



def activate_members(request):
    members = Profile.objects.filter(
        date_of_birth__lte=timezone.now().date() - timezone.timedelta(days=16*365),  
        role__role_name="Member"
    )

    if request.method == "POST":
        member_id = request.POST.get('member_id')
        member = get_object_or_404(Profile, id=member_id)

        activated_member, created = ActivatedMembers.objects.get_or_create(member=member)

        if created:
            activated_member.cardNo = generate_card_number()
            activated_member.save()

        return redirect('display_card', card_no=activated_member.cardNo)

    return render(request, 'executive/activate_members.html', {'members': members})

def display_card(request, card_no):
    activated_member = get_object_or_404(ActivatedMembers, cardNo=card_no)

    context = {
        'member': activated_member.member,
        'card_no': activated_member.cardNo,
        'date_activated': activated_member.date_activated,
        'expiry_date': activated_member.expiry_date,
        'category': 'Premium Member'  
    }
    return render(request, 'executive/card.html', context)

def all_member_cards(request):
    # Query all activated members
    activated_members = ActivatedMembers.objects.all()
    
    # Render the template with the context data
    return render(request, 'executive/all_member_cards.html', {'activated_members': activated_members})


@login_required
def unlock_account(request, user_id):
    profile = get_object_or_404(Profile, staff_id=user_id)
    profile.unlock_account()
    messages.success(request, f'Account for {profile.full_names} has been unlocked.')
    return redirect('admin:index')


def profile_detail(request):
    profile = Profile.objects.get(staff=request.user)
    context = {
        'profile': profile,
        'title': 'Profile Details'
    }
    return render(request, 'user/profile_detail.html', context)

def record_detail(request, profile_id):
    profile = get_object_or_404(Profile, id=profile_id)
    return render(request, 'user/record_detail.html', {'profile': profile})

def profile_details(request, profile_id):
    profile = get_object_or_404(Profile, id=profile_id)  
    return render(request, 'user/profile_details.html', {'profile': profile})


def register(request):
    regions = Region.objects.all()
    
    if request.method == 'POST':
        user_form = CreateUserProfileForm(request.POST, request.FILES)
        
        if user_form.is_valid():
            try:
                with transaction.atomic():
                    # Create User instance
                    user = User.objects.create_user(
                        username=user_form.cleaned_data['email_address'],
                        email=user_form.cleaned_data['email_address'],
                        password=user_form.cleaned_data['password1']
                    )
                    
                    # Create Profile instance
                    profile = Profile.objects.create(
                        staff=user,
                        full_names=user_form.cleaned_data['full_names'],
                        category=user_form.cleaned_data.get('category', 'user'),
                        email_address=user_form.cleaned_data['email_address'],
                        phone_number=user_form.cleaned_data['phone_number'],
                        country_code=user_form.cleaned_data['country_code'],
                        WhatsApp_No=user_form.cleaned_data.get('WhatsApp_No', '0000000000'),
                        gender=user_form.cleaned_data['gender'],
                        date_of_birth=user_form.cleaned_data['date_of_birth'],
                        region=user_form.cleaned_data.get('region'),
                        district=user_form.cleaned_data.get('district'),
                        county=user_form.cleaned_data.get('county'),
                        village=user_form.cleaned_data.get('village'),
                        polling=user_form.cleaned_data.get('polling'),
                        ethnicity=user_form.cleaned_data.get('ethnicity'),
                        role=user_form.cleaned_data.get('role')
                    )
                    
                    # Handle image uploads if provided
                    if 'image' in request.FILES:
                        profile.image = request.FILES['image']
                    if 'nin_app' in request.FILES:
                        profile.nin_app = request.FILES['nin_app']
                    
                    profile.save()
                    
                    # Log the user in
                    login(request, user)
                    messages.success(request, 'Registration successful! Welcome!')
                    return redirect('profile')
                    
            except Exception as e:
                # Log the error for debugging
                print(f"Registration error: {str(e)}")
                messages.error(request, 'Registration failed. Please try again.')
                return redirect('register')
        else:
            for field, errors in user_form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        user_form = CreateUserProfileForm()
    
    context = {
        'user_form': user_form,
        'title': 'Register',
        'regions': regions
    }
    
    return render(request, 'user/register.html', context)



def assign_role(request, profile_id):
    profile = get_object_or_404(Profile, id=profile_id)

    if request.method == 'POST':
        form = AssignRoleForm(request.POST)
        if form.is_valid():
            role = form.cleaned_data['role']  # This should be the Role object
            profile.role = role  # Assign the Role object directly
            profile.save()
            return redirect('profile_detail', profile_id=profile.id)  # Redirect to the profile detail view
    else:
        form = AssignRoleForm()

    return render(request, 'user/assign_role.html', {'form': form, 'profile': profile})



# @login_required
def users(request):
    profiles = Profile.objects.all()
    return render(request, 'user/register.html', {'profiles': profiles})


def logout(request):
    print("Entering custom_logout_view")
    auth_logout(request)
    print("User logged out")
    return redirect('landing')

@login_required
def user_profile(request):
    profile = Profile.objects.get(staff=request.user)
    return render(request, 'user/profile.html', {'profile': profile})


@login_required
def user_delete(request, pk):
    user = get_object_or_404(User, pk=pk)
    profile = get_object_or_404(Profile, staff=user)
    if request.method == 'POST':
        user.delete()
        return redirect('users')  # user list view
    return render(request, 'product/user_delete.html', {'profile': profile})


@login_required
def user_update(request, pk):
    user = get_object_or_404(User, pk=pk)
    profile = get_object_or_404(Profile, staff=user)

    if request.method == 'POST':
        form = EditUserProfileForm(request.POST, request.FILES, instance=profile, user_instance=user)
        if form.is_valid():
            form.save()
            update_session_auth_hash(request, user)  # Keep the user logged in after password change
            return redirect('profile')  # Redirect to the profile page after successful update
    else:
        form = EditUserProfileForm(instance=profile, user_instance=user)

    return render(request, 'user/user_update.html', {'form': form})

@login_required
def profile(request):
    profile = Profile.objects.get(staff=request.user)
    return render(request, 'user/profile.html', {'profile': profile})

@login_required
def user_logs(request):
    logs = UserLog.objects.all().order_by('-login_time')
    return render(request, 'user/user_logs.html', {'logs': logs})

def is_staff_or_admin(user):
    return user.is_staff or user.is_superuser

# @user_passes_test(is_staff_or_admin)
def locked_accounts_list(request):
    locked_profiles = Profile.objects.filter(is_account_locked=True)
    return render(request, 'user/locked_accounts.html', {'locked_profiles': locked_profiles})

# @user_passes_test(is_staff_or_admin)
def unlock_account(request, user_id):
    profile = get_object_or_404(Profile, staff_id=user_id)
    if request.method == 'POST':
        profile.unlock_account()
        messages.success(request, f'Account for {profile.full_names} has been unlocked.')
        return redirect('locked_accounts_list')
    return render(request, 'user/comfirm_unlock.html', {'profile': profile})

@login_required
# @user_passes_test(lambda u: u.is_superuser)
def failed_login_attempts_view(request):
    attempts_list = FailedLoginAttempt.objects.all().order_by('-attempt_time')
    
    paginator = Paginator(attempts_list, 50)  # Show 50 attempts per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'attempts': page_obj,
    }
    
    return render(request, 'user/failed_login_attempts.html', context)


def user_list(request):
    search_query = request.GET.get('search', '')
    
    profiles = Profile.objects.all()
    if search_query:
        profiles = profiles.filter(
            Q(full_names__icontains=search_query) |
            Q(email_address__icontains=search_query) |
            Q(phone_number__icontains=search_query) |
            Q(region__name__icontains=search_query) |
            Q(district__name__icontains=search_query)
        )
    
    paginator = Paginator(profiles, 10)  
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'title': 'User Management'
    }
    return render(request, 'user/users_list.html', context)