# core/management/commands/promote_students.py

from django.core.management.base import BaseCommand
from django.utils import timezone
from .models import StudentProfile

class Command(BaseCommand):
    help = "Promote all students to the next classroom once per year"

    def handle(self, *args, **kwargs):
        current_year = timezone.now().year
        students = StudentProfile.objects.all()
        promoted_count = 0

        for student in students:
            if student.year_promoted < current_year and student.classroom and student.classroom.next_class:
                student.classroom = student.classroom.next_class
                student.year_promoted = current_year
                student.save()
                promoted_count += 1

        self.stdout.write(self.style.SUCCESS(f"{promoted_count} students were promoted successfully!"))

#python manage.py promote
