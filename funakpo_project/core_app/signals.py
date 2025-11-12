from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from funakpo_app.models import CustomUser
from.models import StudentProfile,TeacherProfile
import uuid
from django.utils import timezone





def generate_admission_no():
    """Generate unique admission number e.g. STU-2025-XXXX"""
    return f"STU-{timezone.now().year}-{uuid.uuid4().hex[:4].upper()}"


def generate_staff_id():
    """Generate unique staff ID e.g. TCH-2025-XXXX"""
    return f"TCH-{timezone.now().year}-{uuid.uuid4().hex[:4].upper()}"


@receiver(post_save, sender=CustomUser)
def create_user_profiles(sender, instance, created, **kwargs):
    if created:
        if instance.role == "student":
            StudentProfile.objects.create(
                user=instance,
                admission_no=generate_admission_no()
            )
        elif instance.role == "teacher":
            TeacherProfile.objects.create(
                user=instance,
                staff_id=generate_staff_id()
            )