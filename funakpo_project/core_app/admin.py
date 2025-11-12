from django.contrib import admin

# Register your models here.

from .models import (
     AdminProfile, TeacherProfile, StudentProfile,
    ClassRoom, Subject, Attendance, Exam, Result, Announcement
)

admin.site.register(AdminProfile)
admin.site.register(TeacherProfile)
admin.site.register(StudentProfile)
admin.site.register(ClassRoom)
admin.site.register(Subject)
admin.site.register(Attendance)
admin.site.register(Exam)
admin.site.register(Result)
admin.site.register(Announcement)