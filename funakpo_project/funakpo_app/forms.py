from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser, NewsEvent
from .models import Profile

class UserRegistrationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'first_name', 'last_name', 'role', 'profile_picture']



class EmailForm(forms.Form):
    subject = forms.CharField(max_length=255, label="Email Subject")
    message = forms.CharField(widget=forms.Textarea(attrs={'rows': 5}), label="Message Body")
    recipients = forms.ModelMultipleChoiceField(
        queryset=CustomUser.objects.filter(role ='student'),
        widget=forms.CheckboxSelectMultiple,
        label="Select Recipients"
    )

class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['bio', 'phone', 'address']



class NewsEventForm(forms.ModelForm):
    class Meta:
        model = NewsEvent
        fields = ["title", "body", "type", "image", "event_date", "visible"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "body": forms.Textarea(attrs={"class": "form-control", "rows": 5}),
            "type": forms.Select(attrs={"class": "form-select"}),
            "event_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "visible": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

from .models import TeamMember

class TeamMemberForm(forms.ModelForm):
    class Meta:
        model = TeamMember
        fields = ["full_name", "role", "image", "facebook", "twitter", "instagram"]



from .models import GalleryPhoto

class GalleryPhotoForm(forms.ModelForm):
    class Meta:
        model = GalleryPhoto
        fields = ["title", "image", "description"]




from .models import Appointment

class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ["guardian_name", "guardian_email", "course_type", "car_type", "message"]
        widgets = {
            "guardian_name": forms.TextInput(attrs={
                "class": "form-control border-0", "placeholder": "Your Name", "id": "gname"
            }),
            "guardian_email": forms.EmailInput(attrs={
                "class": "form-control border-0", "placeholder": "Your Email", "id": "gmail"
            }),
            "course_type": forms.TextInput(attrs={
                "class": "form-control border-0", "placeholder": "Course Type", "id": "cname"
            }),
            "car_type": forms.TextInput(attrs={
                "class": "form-control border-0", "placeholder": "Car Type", "id": "cage"
            }),
            "message": forms.Textarea(attrs={
                "class": "form-control border-0", "placeholder": "Leave a message here",
                "id": "message", "style": "height:100px"
            }),
        }
