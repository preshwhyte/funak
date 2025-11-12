# accounts/forms.py
from django import forms
from .models import Result, ClassRoom, Subject,StudentProfile,TeacherProfile




class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = StudentProfile
        fields = ['user', 'admission_no', 'dob','classroom','year_promoted','guardian_name','guardian_phone']




class TeacherProfileForm(forms.ModelForm):
    class Meta:
        model = TeacherProfile
        fields = ["specialization", "phone_no", "teacher_address"]  # adjust to your fields





class ResultForm(forms.ModelForm):
    class Meta:
        model = Result
        fields = ['midterm_score', 'final_exam_score']
        widgets = {
            'midterm_score': forms.NumberInput(attrs={'step': '0.01', 'min': 0}),
            'final_exam_score': forms.NumberInput(attrs={'step': '0.01', 'min': 0}),
        }


# core/forms.py



class ClassRoomForm(forms.ModelForm):
    class Meta:
        model = ClassRoom
        fields = ['name', 'description', 'level', 'next_class']

class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ["name", "code", "classroom", "teachers"]
        widgets = {
            "teachers": forms.CheckboxSelectMultiple  # allows multiple teacher selection
        }

# core/forms.py

# core/forms.py
from django import forms
from .models import Attendance

class AttendanceInlineForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ['student', 'status']
        widgets = {
            'student': forms.HiddenInput(),
            'status': forms.RadioSelect  # ✅ radio buttons
        }

# A formset so multiple students can be marked at once
AttendanceFormSet = forms.modelformset_factory(
    Attendance,
    form=AttendanceInlineForm,
    extra=0
)

#Exams and result----
from .models import Exam, Result

class ExamForm(forms.ModelForm):
    class Meta:
        model = Exam
        fields = ["title", "classroom", "date", "exam_type"]

        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "classroom": forms.Select(attrs={"class": "form-select"}),
            "date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "exam_type": forms.Select(attrs={"class": "form-select"}),
        }


class ResultForm(forms.ModelForm):
    class Meta:
        model = Result
        fields = ['midterm_score', 'final_exam_score']
        widgets = {
            'midterm_score': forms.NumberInput(attrs={
                'class': 'form-control', 'min': 0, 'max': 100, 'step': 0.01
            }),
            'final_exam_score': forms.NumberInput(attrs={
                'class': 'form-control', 'min': 0, 'max': 100, 'step': 0.01
            }),
        }


class ResultEditForm(forms.ModelForm):
    class Meta:
        model = Result
        fields = ['midterm_score', 'final_exam_score']
        widgets = {
            'midterm_score': forms.NumberInput(attrs={
                'class': 'form-control text-center',
                'step': '0.01',
                'min': '0',
                'max': '100',
            }),
            'final_exam_score': forms.NumberInput(attrs={
                'class': 'form-control text-center',
                'step': '0.01',
                'min': '0',
                'max': '100',
            }),
        }

#-----announcements----
from .models import Announcement

class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ['title', 'body', 'audience', 'visible']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'body': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'audience': forms.Select(attrs={'class': 'form-select'}),
            'visible': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }