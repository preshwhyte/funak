from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth import logout
from .models import StudentProfile, SystemControl

class StudentRestrictionMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated and hasattr(request.user, "student_profile"):
            student = request.user.student_profile
            control = SystemControl.objects.first()

            if control and control.restrict_all_students:
                if not student.is_login_allowed:
                    logout(request)  # terminate session immediately
                    messages.error(request, "Your login has been restricted by the Admin.")
                    return redirect("login")

            elif not student.is_login_allowed:  # when global restriction is off
                logout(request)
                messages.error(request, "Your login has been restricted by the Admin.")
                return redirect("login")

        return self.get_response(request)
