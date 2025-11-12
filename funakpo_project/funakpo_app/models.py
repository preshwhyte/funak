from django.db import models
from django.contrib.auth.models import AbstractUser
# Create your models here.




class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('teacher', 'Teacher'),
        ('student', 'Student'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)

    def is_admin(self):
        return self.role == 'admin'
    
    def is_teacher(self):
        return self.role == 'teacher'
    
    def is_student(self):
        return self.role == 'student'
    

class Profile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    bio = models.TextField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"


class NewsEvent(models.Model):
    EVENT_TYPES = (
        ("news", "News"),
        ("event", "Event"),
    )

    title = models.CharField(max_length=255)
    body = models.TextField()
    type = models.CharField(max_length=10, choices=EVENT_TYPES, default="news")
    image = models.ImageField(upload_to="news_events/", null=True, blank=True)
    event_date = models.DateField(null=True, blank=True)  # only used if type = event

    created_by = models.ForeignKey(
        CustomUser, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="news_events"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    visible = models.BooleanField(default=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
    
class TeamMember(models.Model):
    full_name = models.CharField(max_length=255)
    role = models.CharField(max_length=100, default="Trainer")
    image = models.ImageField(upload_to="team/", blank=True, null=True)
    facebook = models.URLField(blank=True, null=True)
    twitter = models.URLField(blank=True, null=True)
    instagram = models.URLField(blank=True, null=True)

    class Meta:
        ordering = ["full_name"]

    def __str__(self):
        return self.full_name
    


class GalleryPhoto(models.Model):
    title = models.CharField(max_length=255, blank=True, null=True)
    image = models.ImageField(upload_to="gallery/")
    description = models.TextField(blank=True, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self):
        return self.title if self.title else f"Photo {self.id}"



class Appointment(models.Model):
    guardian_name = models.CharField(max_length=150)
    guardian_email = models.EmailField()
    course_type = models.CharField(max_length=150)
    car_type = models.CharField(max_length=150)
    message = models.TextField(blank=True, null=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-submitted_at']

    def __str__(self):
        return f"{self.guardian_name} - {self.course_type}"

class SentEmail(models.Model):
    subject = models.CharField(max_length=255)
    message = models.TextField()
    recipients = models.ManyToManyField(CustomUser, related_name='sent_emails')
    sent_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Email: {self.subject} ({self.sent_at.strftime('%Y-%m-%d %H:%M')})"