from django.shortcuts import render,redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from .forms import UserRegistrationForm, ProfileUpdateForm
from .models import CustomUser,Profile, SentEmail

from django.contrib.auth.decorators import login_required
# Create your views here.

import csv
from django.http import HttpResponse

from django.core.mail import send_mail
from django.conf import settings
from .forms import AppointmentForm,EmailForm
from .models import Appointment

def index(request):
    members = TeamMember.objects.order_by("id")[:4]
    photos = GalleryPhoto.objects.order_by("id")[:6]
    if request.method == "POST":
        form = AppointmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("appointment_success")
    else:
        form = AppointmentForm()
    return render(request, "accounts/index.html", {"members": members,"photos": photos,"form": form})

def appointment_success(request):
    return render(request, "accounts/appointment_success.html")

def appointment_csv(request):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="appointments.csv"'

    writer = csv.writer(response)
    writer.writerow(["Name", "Email", "Course", "Car Type", "Message", "Created At"])
    for appt in Appointment.objects.all():
        writer.writerow([appt.guardian_name, appt.guardian_email, appt.course_type,
                         appt.car_type, appt.message, appt.submitted_at])
    return response

def send_email_view(request):
    if request.method == 'POST':
        form = EmailForm(request.POST)
        if form.is_valid():
            subject = form.cleaned_data['subject']
            message = form.cleaned_data['message']
            recipients = form.cleaned_data['recipients']

            # Get list of email addresses
            
            recipient_list = [user.email for user in recipients if user.email]

            if recipient_list:
                send_mail(
                    subject,
                    message,
                    settings.DEFAULT_FROM_EMAIL,
                    recipient_list,
                    fail_silently=False,
                )

                # Save record to database
                email_record = SentEmail.objects.create(subject=subject, message=message)
                email_record.recipients.set(recipients)

                messages.success(request, f"Email sent successfully to {len(recipient_list)} user(s).")
                return redirect('send_email')
            else:
                messages.error(request, "No valid email addresses found among selected users.")
    else:
        form = EmailForm()

    return render(request, 'accounts/send_email.html', {'form': form})




def about(request):
    members = TeamMember.objects.order_by("id")[:4]
    return render(request, "accounts/about.html",{"members": members})

def news(request):

    return render(request, "accounts/news.html")

def courses(request):

    return render(request, "accounts/courses.html")


def contact(request):

    return render(request, "accounts/contact.html")



def register_view(request):
    if request.method == "POST":
        form = UserRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            messages.success(request, f"Account created for {user.username}. You can now login.")
            return redirect('login')
    else:
        form = UserRegistrationForm()
    return render(request, 'auth/register.html', {'form': form})


#@login_required
def profile_view(request):
    # Fetch the logged-in user's profile from the database
    profile = get_object_or_404(Profile, user=request.user)

    return render(request, 'auth/profile.html', {"profile": profile})

@login_required
def profile_update_section_view(request):
    profile = request.user.profile
    if request.method == "POST":
        form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('profile')
    else:
        form = ProfileUpdateForm(instance=profile)
    return render(request, "auth/profile_update_section.html", {"form": form})



def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")

            # Redirect based on user role
            if user.is_admin():
                return redirect('admin_dashboard')
            elif user.is_teacher():
                return redirect('teacher_dashboard')
            else:
                return redirect('student_dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    return render(request, "auth/login.html")


#@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("login")


# core/views.py

from .models import NewsEvent
from .forms import NewsEventForm

def news_event_list(request):
    items = NewsEvent.objects.filter(visible=True)
    
    return render(request, "accounts/news_event_list.html", {"items": items})


def news_event_detail(request, pk):
    item = get_object_or_404(NewsEvent, pk=pk, visible=True)
    return render(request, "accounts/news_event_detail.html", {"item": item})


@login_required
def news_event_create(request):
    if request.method == "POST":
        form = NewsEventForm(request.POST, request.FILES)
        if form.is_valid():
            news_event = form.save(commit=False)
            news_event.created_by = request.user
            news_event.save()
            return redirect("news_event_list")
    else:
        form = NewsEventForm()
    return render(request, "accounts/news_event_form.html", {"form": form})

from django.http import HttpResponseForbidden

@login_required
def news_event_edit(request, pk):
    item = get_object_or_404(NewsEvent, pk=pk)

    # only the creator or admin/teacher can edit
    if request.user != item.created_by and request.user.role not in ["admin", "teacher"]:
        return HttpResponseForbidden("You are not allowed to edit this item.")

    if request.method == "POST":
        form = NewsEventForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            form.save()
            return redirect("news_event_detail", pk=item.pk)
    else:
        form = NewsEventForm(instance=item)

    return render(request, "accounts/news_event_form.html", {"form": form, "edit": True})


@login_required
def news_event_delete(request, pk):
    item = get_object_or_404(NewsEvent, pk=pk)

    # only the creator or admin/teacher can delete
    if request.user != item.created_by and request.user.role not in ["admin", "teacher"]:
        return HttpResponseForbidden("You are not allowed to delete this item.")

    if request.method == "POST":
        item.delete()
        return redirect("news_event_list")

    return render(request, "accounts/news_event_confirm_delete.html", {"item": item})



from .models import TeamMember
from .forms import TeamMemberForm

# Homepage - show only 4 members
def team_home(request):
    members = TeamMember.objects.all()[:4]
    return render(request, "team/team_home.html", {"members": members})

# See More - show all members
def team_list(request):
    members = TeamMember.objects.all()
    return render(request, "accounts/team_list.html", {"members": members})

# Add Team Member
def team_create(request):
    if request.method == "POST":
        form = TeamMemberForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("team_list")
    else:
        form = TeamMemberForm()
    return render(request, "accounts/team_form.html", {"form": form, "title": "Add Team Member"})

# Edit Team Member
def team_edit(request, pk):
    member = get_object_or_404(TeamMember, pk=pk)
    if request.method == "POST":
        form = TeamMemberForm(request.POST, request.FILES, instance=member)
        if form.is_valid():
            form.save()
            return redirect("team_list")
    else:
        form = TeamMemberForm(instance=member)
    return render(request, "accounts/team_form.html", {"form": form, "title": "Edit Team Member"})





from .models import GalleryPhoto
from .forms import GalleryPhotoForm

# Homepage (show first 6 photos only)
def gallery_home(request):
    photos = GalleryPhoto.objects.order_by("id")[:6]
    return render(request, "/gallery_home.html", {"photos": photos})

# See More page
def gallery_list(request):
    photos = GalleryPhoto.objects.all()
    return render(request, "accounts/gallery_list.html", {"photos": photos})

# Add photo (admin only)
def gallery_create(request):
    if request.method == "POST":
        form = GalleryPhotoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("gallery_list")
    else:
        form = GalleryPhotoForm()
    return render(request, "accounts/gallery_form.html", {"form": form, "title": "Add Photo"})

# Edit photo (admin only)
def gallery_edit(request, pk):
    photo = get_object_or_404(GalleryPhoto, pk=pk)
    if request.method == "POST":
        form = GalleryPhotoForm(request.POST, request.FILES, instance=photo)
        if form.is_valid():
            form.save()
            return redirect("gallery_list")
    else:
        form = GalleryPhotoForm(instance=photo)
    return render(request, "accounts/gallery_form.html", {"form": form, "title": "Edit Photo"})








