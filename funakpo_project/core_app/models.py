
from django.db import models
from django.utils import timezone
from django.conf import settings
from decimal import Decimal

import uuid
from django.db.models.signals import post_save
from django.dispatch import receiver
# ---------- Core User Model ----------


# ---------- Admin Profile ----------
class AdminProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="admin_profile")
    position = models.CharField(max_length=100, default="System Administrator")
    office = models.CharField(max_length=150, blank=True, null=True)

    def __str__(self):
        return f"Admin: {self.user.username}"
    



# ---------- Teacher Profile ----------
class TeacherProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="teacher_profile")
    staff_id = models.CharField(max_length=50, unique=True, blank=True)
    department = models.CharField(max_length=120, blank=True, null=True)
    specialization = models.CharField(max_length=120, blank=True, null=True)
    phone_no=models.PositiveIntegerField(blank=True, null=True)
    teacher_address = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"Teacher: {self.user.username}"


# ---------- Student Profile ----------
class StudentProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="student_profile")
    admission_no = models.CharField(max_length=50, unique=True, blank=True)
    dob = models.DateField(blank=True, null=True)
    classroom = models.ForeignKey('ClassRoom', on_delete=models.SET_NULL, null=True, blank=True, related_name="students")
    year_promoted = models.PositiveIntegerField(default=timezone.now().year)
    guardian_name = models.CharField(max_length=255, blank=True, null=True)
    guardian_phone = models.CharField(max_length=20, blank=True, null=True)
    guardian_address = models.CharField(max_length=100, blank=True, null=True)
    is_login_allowed = models.BooleanField(default=True)  # individual restriction

    def __str__(self):
        return f"Student: {self.user.username} -{self.classroom} ({self.admission_no})"

    # 🔑 Individual restriction flag


    def can_login(self):
        """
        Final decision:
        - If global restriction is ON → only students with is_login_allowed=True can login.
        - If global restriction is OFF → respect each student's is_login_allowed.
        """
        control = SystemControl.get_solo()
        if control.restrict_all_students:
            return self.is_login_allowed
        return self.is_login_allowed


class SystemControl(models.Model):
    # Only one row should ever exist
    restrict_all_students = models.BooleanField(default=False)

    def __str__(self):
        return "System Control"

    @classmethod
    def get_solo(cls):
        """Always return the single global control object."""
        obj, _ = cls.objects.get_or_create(id=1)
        return obj


# ---------- ClassRoom Model ----------
class ClassRoom(models.Model):
    name = models.CharField(max_length=100)  # e.g., "JSS1A", "SS2B"
    description = models.TextField(blank=True, null=True)
    teacher = models.ForeignKey(
        "TeacherProfile", on_delete=models.SET_NULL,
        null=True, blank=True, related_name="classrooms"
    )
    level = models.PositiveIntegerField(default=1)  # promotion order
    next_class = models.ForeignKey(
        'self',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='previous_class'
    )

    class Meta:
        verbose_name = "Classroom"
        verbose_name_plural = "Classrooms"
        ordering = ["level"]

    def __str__(self):
        return self.name
# ---------- Subjects ----------
class Subject(models.Model):
    name = models.CharField(max_length=100)  # e.g., Mathematics, English
    code = models.CharField(max_length=20, blank=True, null=True)  # optional subject code
    classroom = models.ForeignKey(
        "ClassRoom", on_delete=models.CASCADE, related_name="subjects" ,null=True
    )
    teachers = models.ManyToManyField(
        settings.AUTH_USER_MODEL, limit_choices_to={'role': 'teacher'}, related_name="subjects"
    )

    class Meta:
        verbose_name = "Subject"
        verbose_name_plural = "Subjects"
        unique_together = ("name", "classroom")  # e.g., JSS1A cannot have 2 Maths

    def __str__(self):
        return f"{self.name} - {self.classroom}"


# ---------- Attendance ----------
class Attendance(models.Model):
    ATTENDANCE_STATUS = (
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('late', 'Late'),
        ('excused', 'Excused'),
    )
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="attendance")
    date = models.DateField(default=timezone.localdate)
    status = models.CharField(max_length=10, choices=ATTENDANCE_STATUS, default='present')

    class Meta:
        unique_together = ('student', 'date')
        ordering = ['-date']

    def __str__(self):
        return f"{self.student} - {self.date} - {self.status}"


# ---------- Exams & Results ----------
class Exam(models.Model):
    EXAM_TYPES = (
        ('midterm', 'Midterm'),
        ('final', 'Final'),
        ('quiz', 'Quiz'),
    )
    title = models.CharField(max_length=120)
    classroom = models.ForeignKey(ClassRoom, on_delete=models.CASCADE, related_name="exams", null=True, blank=True)
    date = models.DateField()
    exam_type = models.CharField(max_length=50, choices=EXAM_TYPES, blank=True, null=True)

    def __str__(self):
        return f"{self.title} - {self.classroom.name} ({self.exam_type})"

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP



from decimal import Decimal, ROUND_HALF_UP, InvalidOperation


class Result(models.Model):
    student = models.ForeignKey('StudentProfile', on_delete=models.CASCADE, related_name="results")
    exam = models.ForeignKey('Exam', on_delete=models.CASCADE, related_name="results")
    subject = models.ForeignKey('Subject', on_delete=models.CASCADE)

    midterm_score = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('0.00'))
    final_exam_score = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('0.00'))
    total_score = models.DecimalField(max_digits=6, decimal_places=2, editable=False, default=Decimal('0.00'))
    grade = models.CharField(max_length=3, blank=True, null=True)
    remark = models.CharField(max_length=50, blank=True, null=True)

    class Meta:
        unique_together = ('student', 'exam', 'subject')

    def clean_decimal(self, value):
        """Convert any numeric-like input safely to Decimal."""
        try:
            if value in [None, '']:
                return Decimal('0.00')

            # Ensure value is Decimal
            if not isinstance(value, Decimal):
                value = Decimal(str(value))

            # Quantize to two decimal places
            return value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        except (InvalidOperation, TypeError, ValueError):
            return Decimal('0.00')

    def save(self, *args, **kwargs):
        # Convert and clean all numeric values before saving
        self.midterm_score = self.clean_decimal(self.midterm_score)
        self.final_exam_score = self.clean_decimal(self.final_exam_score)

        # Safely compute total
        self.total_score = (self.midterm_score + self.final_exam_score).quantize(Decimal('0.01'))

        # Convert to float only for grading logic
        t = float(self.total_score)

        # Grading (WAEC standard)
        if t >= 75:
            self.grade, self.remark = "A1", "Excellent"
        elif t >= 70:
            self.grade, self.remark = "B2", "Very Good"
        elif t >= 65:
            self.grade, self.remark = "B3", "Good"
        elif t >= 60:
            self.grade, self.remark = "C4", "Credit"
        elif t >= 55:
            self.grade, self.remark = "C5", "Credit"
        elif t >= 50:
            self.grade, self.remark = "C6", "Credit"
        elif t >= 45:
            self.grade, self.remark = "D7", "Pass"
        elif t >= 40:
            self.grade, self.remark = "E8", "Pass"
        else:
            self.grade, self.remark = "F9", "Fail"

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.student.user.username} - {self.subject.name}: {self.total_score} ({self.grade})"

class Announcement(models.Model):
    AUDIENCE_CHOICES = (
        ('all', 'All Users'),
        ('students', 'Students'),
        ('teachers', 'Teachers'),
        ('admins', 'Admins'),
    )

    title = models.CharField(max_length=255)
    body = models.TextField()
    audience = models.CharField(max_length=20, choices=AUDIENCE_CHOICES, default='all')

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="announcements"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    visible = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title