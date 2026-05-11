from django import forms
from django.forms import ModelForm
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import *
from .models import Profile, CATEGORY_USER
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.core.validators import EmailValidator, RegexValidator

class RegionForm(forms.ModelForm):
    class Meta:
        model = Region
        fields = ['region_name']

class DistrictForm(forms.ModelForm):
    class Meta:
        model = District
        fields = ['district_name', 'region']

class CountyForm(forms.ModelForm):
    class Meta:
        model = County
        fields = ['county_name', 'district', 'region']

class VillageForm(forms.ModelForm):
    class Meta:
        model = Village
        fields = ['village_name', 'district', 'region', 'county']

class PollingForm(forms.ModelForm):
    class Meta:
        model = Polling
        fields = ['polling_name', 'district', 'region', 'county', 'village']

class EthnicityForm(forms.ModelForm):
    class Meta:
        model = Ethnicity
        fields = ['ethnicity_name']

class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ['title', 'date', 'description', 'image']

class AssignRoleForm(forms.Form):
    role = forms.ModelChoiceField(queryset=Role.objects.all(), empty_label="Select a Role")

class EditUserProfileForm(ModelForm):
    username = forms.CharField(max_length=150, required=True)
    full_names = forms.CharField(max_length=100)
    password1 = forms.CharField(widget=forms.PasswordInput, required=False)
    password2 = forms.CharField(widget=forms.PasswordInput, required=False)
    category = forms.ChoiceField(choices=CATEGORY_USER, required=True)
    address = forms.CharField(max_length=255, required=True)
    whatsapp_no = forms.CharField(max_length=15, required=True, label="WhatsApp Number")
    image = forms.ImageField(required=False)

    class Meta:
        model = Profile
        fields = ['username', 'full_names', 'password1', 'password2', 'category', 'address', 'whatsapp_no', 'image']

    def __init__(self, *args, **kwargs):
        user_instance = kwargs.pop('user_instance', None)
        super().__init__(*args, **kwargs)
        
        if user_instance:
            self.fields['username'].initial = user_instance.username

        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'

    def save(self, commit=True):
        profile = super().save(commit=False)
        user = profile.staff
        
        user.username = self.cleaned_data['username']
        password1 = self.cleaned_data['password1']
        password2 = self.cleaned_data['password2']
        
        if password1 and password1 == password2:
            user.set_password(password1)
        
        if commit:
            user.save()
            profile.save()
        
        return profile


class CustomAuthenticationForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'}))

class CarouselImageForm(forms.ModelForm):
    class Meta:
        model = CarouselImage
        fields = ['image', 'alt_text']

from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from django.core.validators import EmailValidator, RegexValidator
from .models import Region, District, County, Village, Polling, Ethnicity

# class CustomAuthenticationForm(AuthenticationForm):
#     category = forms.ChoiceField(choices=CATEGORY_USER, required=True)

#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         for field in self.fields.values():
#             field.widget.attrs['class'] = 'form-control'

class CreateUserProfileForm(UserCreationForm):
    
    full_names = forms.CharField(max_length=100)
    category = forms.ChoiceField(choices=CATEGORY_USER, required=True)

  
    email_address = forms.EmailField(
        max_length=254,
        required=True,
        validators=[EmailValidator()],
        widget=forms.EmailInput(attrs={'placeholder': 'Enter your email'})
    )

    phone_number = forms.CharField(
        max_length=20,
        required=True,
        validators=[
            RegexValidator(
                regex=r'^[\+]\d{1,3}[\s-]?\d{10,13}$',
                message="Invalid phone number format"
            )
        ]
    )

    country_code = forms.CharField(
        max_length=5,
        required=True
    )

    gender = forms.ChoiceField(
        choices=[('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')],
        required=True
    )

    date_of_birth = forms.DateField(
        required=True,
        widget=forms.DateInput(attrs={'type': 'date'})
    )

   
    region = forms.ModelChoiceField(
        queryset=Region.objects.all(),
        empty_label="Select Region",
        required=True
    )

    district = forms.ModelChoiceField(
        queryset=District.objects.none(),
        empty_label="Select District",
        required=True
    )

    county = forms.ModelChoiceField(
        queryset=County.objects.none(),
        empty_label="Select County",
        required=True
    )

    village = forms.ModelChoiceField(
        queryset=Village.objects.none(),
        empty_label="Select Village",
        required=True
    )

    polling = forms.ModelChoiceField(
        queryset=Polling.objects.none(),
        empty_label="Select Polling Station",
        required=True
    )

    ethnicity = forms.ModelChoiceField(
        queryset=Ethnicity.objects.all(),
        empty_label="Select Ethnicity",
        required=True
    )

 
    image = forms.ImageField(required=False)
    
    nin_app = forms.ImageField(
        required=False,
        help_text='Upload your National ID'
    )

    class Meta:
        model = User
        fields = [
            'full_names',
            'email_address',
            'phone_number',
            'country_code',
            'password1',
            'password2',
            'category',
            'gender',
            'date_of_birth',
            'region',
            'district',
            'county',
            'village',
            'polling',
            'ethnicity',
            'image',
            'nin_app'
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'

 
        if 'region' in self.data:
            try:
                region_id = int(self.data.get('region'))
                self.fields['district'].queryset = District.objects.filter(
                    region_id=region_id
                )
            except (ValueError, TypeError):
                pass

        if 'district' in self.data:
            try:
                district_id = int(self.data.get('district'))
                self.fields['county'].queryset = County.objects.filter(
                    district_id=district_id
                )
                self.fields['ethnicity'].queryset = Ethnicity.objects.all(
                    
                )
            except (ValueError, TypeError):
                pass

        if 'county' in self.data:
            try:
                county_id = int(self.data.get('county'))
                self.fields['village'].queryset = Village.objects.filter(
                    county_id=county_id
                )
            except (ValueError, TypeError):
                pass

        if 'village' in self.data:
            try:
                village_id = int(self.data.get('village'))
                self.fields['polling'].queryset = Polling.objects.filter(
                    village_id=village_id
                )
            except (ValueError, TypeError):
                pass

    def clean_email_address(self):
        email = self.cleaned_data.get('email_address')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('This email address is already in use.')
        return email

    def clean_phone_number(self):
        phone = self.cleaned_data.get('phone_number')
        if not phone.startswith('+'):
            raise forms.ValidationError('Phone number must start with country code (e.g., +256)')
        return phone

    def clean(self):
        cleaned_data = super().clean()
        region = cleaned_data.get('region')
        district = cleaned_data.get('district')
        county = cleaned_data.get('county')
        village = cleaned_data.get('village')
        polling = cleaned_data.get('polling')
        ethnicity = cleaned_data.get('ethnicity')

        if district and district.region != region:
            self.add_error('district', 'District must belong to the selected region')

        if county and (county.district != district or county.region != region):
            self.add_error('county', 'County must belong to the selected district')

        if village and (village.county != county or village.district != district or village.region != region):
            self.add_error('village', 'Village must belong to the selected county')

        if polling and (polling.village != village):
            self.add_error('polling', 'Polling station must belong to the selected village')

        return cleaned_data
