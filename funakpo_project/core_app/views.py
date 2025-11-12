# -------------------- IMPORTS --------------------
from decimal import Decimal

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.http import HttpResponse

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image

from .models import (
    TeacherProfile, StudentProfile, AdminProfile,
    ClassRoom, Subject, Attendance, Exam, Result, Announcement, SystemControl,
)
from .forms import (
    ResultForm, ClassRoomForm, ExamForm, AnnouncementForm, SubjectForm,
    AttendanceFormSet, TeacherProfileForm, StudentProfileForm, ResultEditForm
)




# -------------------- HELPERS --------------------
def is_admin(user):
    return user.is_authenticated and getattr(user, "is_admin", False)

def is_teacher(user):
    return hasattr(user, "teacher_profile") or getattr(user, "role", "") == "teacher"

# -------------------- DASHBOARD ROUTING --------------------
@login_required
def dashboard(request):
    """Redirect user to appropriate dashboard based on role."""
    if request.user.role == "admin":
        return redirect("admin_dashboard")
    elif request.user.role == "teacher":
        return redirect("teacher_dashboard")
    elif request.user.role == "student":
        return redirect("student_dashboard")
    return redirect("home")

# -------------------- ADMIN VIEWS --------------------
@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    system_control, _ = SystemControl.objects.get_or_create(id=1)
    students = StudentProfile.objects.select_related("user", "classroom").all()

    context = {
        "total_teachers": TeacherProfile.objects.count(),
        "total_students": StudentProfile.objects.count(),
        "total_classes": ClassRoom.objects.count(),
        "total_subjects": Subject.objects.count(),
        "announcements": Announcement.objects.filter(visible=True)[:5],
        "system_control": system_control,
        "students": students,
    }
    return render(request, "core/admin_dashboard.html", context)

@login_required
@user_passes_test(is_admin)
def toggle_global_restriction(request):
    control = SystemControl.get_solo()
    control.restrict_all_students = not control.restrict_all_students
    control.save()
    state = "enabled" if control.restrict_all_students else "disabled"
    messages.success(request, f"Global student restriction {state}.")
    return redirect("admin_dashboard")

@login_required
@user_passes_test(is_admin)
@require_POST
def bulk_toggle_students(request):
    student_ids = request.POST.getlist("student_ids")
    action = request.POST.get("action")

    if not student_ids:
        messages.warning(request, "No students selected.")
        return redirect("admin_dashboard")

    students = StudentProfile.objects.filter(id__in=student_ids)

    if action == "allow":
        students.update(is_login_allowed=True)
        messages.success(request, f"{students.count()} student(s) access restored.")
    elif action == "restrict":
        students.update(is_login_allowed=False)
        messages.success(request, f"{students.count()} student(s) restricted.")
    else:
        messages.error(request, "Invalid action selected.")

    return redirect("admin_dashboard")

# -------------------- STUDENT MANAGEMENT --------------------
@login_required
@user_passes_test(is_admin)
def student_list(request):
    students = StudentProfile.objects.select_related("user", "classroom").all()
    return render(request, "core/student_list.html", {"students": students})

@login_required
@user_passes_test(is_admin)
def student_edit(request, pk):
    student = get_object_or_404(StudentProfile, pk=pk)
    if request.method == "POST":
        form = StudentProfileForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, "Student profile updated successfully.")
            return redirect("student_list")
        else:
            messages.error(request, "Error updating student profile. Please check the form.")
    else:
        form = StudentProfileForm(instance=student)

    return render(request, "core/student_form.html", {"form": form, "student": student})




# -------------------- STUDENT Promotion1--------------------
@login_required
@user_passes_test(is_admin)
def promote_all_students_view(request):
    """Promote all students to their next class if eligible."""
    current_year = timezone.now().year
    promoted_count = 0

    for student in StudentProfile.objects.select_related("classroom"):
        if student.year_promoted < current_year and student.classroom and student.classroom.next_class:
            student.classroom = student.classroom.next_class
            student.year_promoted = current_year
            student.save()
            promoted_count += 1

    messages.success(request, f"{promoted_count} students have been promoted to the next class.")
    return redirect("admin_dashboard")



# -------------------- STUDENT Promotion2--------------------

def promote_students_view(request):
    if request.user.role != "admin":
        messages.error(request, "You are not authorized to perform this action.")
        return redirect("admin_dashboard")

    promoted_count = 0
    current_year = timezone.now().year
    students = StudentProfile.objects.select_related("classroom").all()

    for student in students:
        if student.classroom and student.classroom.next_class:
            student.classroom = student.classroom.next_class
            student.year_promoted = current_year
            student.save()
            promoted_count += 1

    messages.success(request, f"{promoted_count} students have been promoted to the next class.")
    return redirect("admin_dashboard")


# -------------------- TEACHER MANAGEMENT --------------------
@login_required
def teacher_list(request):
    teachers = TeacherProfile.objects.select_related("user").all()
    return render(request, "core/teacher_list.html", {"teachers": teachers})

@login_required
def teacher_edit(request, pk):
    teacher = get_object_or_404(TeacherProfile, pk=pk)
    if request.method == "POST":
        form = TeacherProfileForm(request.POST, instance=teacher)
        if form.is_valid():
            form.save()
            messages.success(request, "Teacher profile updated successfully.")
            return redirect("teacher_list")
        else:
            messages.error(request, "Error updating teacher profile.")
    else:
        form = TeacherProfileForm(instance=teacher)

    return render(request, "core/teacher_edit.html", {"form": form, "teacher": teacher})

@login_required
@user_passes_test(is_teacher)
def teacher_dashboard(request):
    teacher = request.user.teacher_profile
    classrooms = ClassRoom.objects.filter(teacher=teacher)
    exams = Exam.objects.filter(classroom__in=classrooms)

    context = {
        "teacher": teacher,
        "classrooms": classrooms,
        "exams": exams,
        "students": StudentProfile.objects.filter(classroom__in=classrooms),
        "subjects": Subject.objects.filter(classroom__in=classrooms),
        "announcements": Announcement.objects.filter(visible=True)[:5],
    }
    return render(request, "core/teacher_dashboard.html", context)

# -------------------- EXAMS & RESULTS --------------------
@login_required
@user_passes_test(is_teacher)
def create_exam(request):
    if request.method == "POST":
        form = ExamForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Exam created successfully.")
            return redirect("exam_list")
        else:
            messages.error(request, "Failed to create exam. Please check the form.")
    else:
        form = ExamForm()
    return render(request, "core/create_exam.html", {"form": form})

@login_required
def exam_list(request):
    exams = Exam.objects.all().order_by("-date")
    return render(request, "core/exam_list.html", {"exams": exams})



@login_required
@user_passes_test(is_teacher)
def enter_or_edit_results(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    students = StudentProfile.objects.filter(classroom=exam.classroom)
    subjects = Subject.objects.filter(classroom=exam.classroom)
    results = Result.objects.filter(exam=exam).select_related('student', 'subject')

    # Create a simple lookup dictionary with string keys for easy template access
    results_lookup = {f"{r.student.id}_{r.subject.id}": r for r in results}

    if request.method == "POST":
        for student in students:
            for subject in subjects:
                midterm = request.POST.get(f"midterm_{student.id}_{subject.id}", "0")
                final = request.POST.get(f"final_{student.id}_{subject.id}", "0")

                try:
                    midterm = Decimal(midterm)
                    final = Decimal(final)
                except:
                    midterm = Decimal('0.00')
                    final = Decimal('0.00')

                result, _ = Result.objects.get_or_create(
                    student=student, exam=exam, subject=subject
                )
                result.midterm_score = midterm
                result.final_exam_score = final
                result.save()

        messages.success(request, "✅ Results saved or updated successfully.")
        return redirect("exam_list")

    return render(request, "core/enter_result.html", {
        "exam": exam,
        "students": students,
        "subjects": subjects,
        "results_lookup": results_lookup,
    })











@login_required
@user_passes_test(is_admin)
def all_results_by_exam(request):
    exams = Exam.objects.prefetch_related('results__student__user', 'results__subject')
    context = {'exams': exams}
    return render(request, 'core/all_results_by_exam.html', context)



@login_required
@user_passes_test(is_admin)
def manage_exam_results(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    results = Result.objects.filter(exam=exam).select_related('student__user', 'subject')

    if request.method == "POST":
        for result in results:
            midterm = request.POST.get(f"midterm_{result.id}", result.midterm_score)
            final = request.POST.get(f"final_{result.id}", result.final_exam_score)
            result.midterm_score = midterm
            result.final_exam_score = final
            result.save()
        messages.success(request, "✅ Results updated successfully.")
        return redirect('manage_exam_results', exam_id=exam.id)

    context = {'exam': exam, 'results': results}
    return render(request, 'core/manage_exam_results.html', context)



@login_required
@user_passes_test(is_admin)
def edit_result(request, result_id):
    result = get_object_or_404(Result, id=result_id)
    form = ResultEditForm(request.POST or None, instance=result)
    
    if form.is_valid():
        form.save()
        messages.success(request, "✅ Result updated successfully.")
        return redirect('manage_exam_results', exam_id=result.exam.id)

    context = {'form': form, 'result': result}
    return render(request, 'core/edit_result.html', context)


# -------------------- STUDENT VIEWS --------------------
@login_required
def student_dashboard(request):
    if not hasattr(request.user, "student_profile"):
        messages.error(request, "Not authorized to view student dashboard.")
        return redirect("dashboard")

    student_profile = get_object_or_404(StudentProfile, user=request.user)
    classroom = student_profile.classroom
    subjects = classroom.subjects.all() if classroom else []
    announcements = Announcement.objects.filter(visible=True)[:5]

    context = {
        "student": student_profile,
        "classroom": classroom,
        "subjects": subjects,
        "announcements": announcements,
    }
    return render(request, "core/student_dashboard.html", context)

@login_required
def student_results(request):
    if not hasattr(request.user, "student_profile"):
        messages.error(request, "Not authorized to view results.")
        return redirect("dashboard")

    student_profile = get_object_or_404(StudentProfile, user=request.user)
    results = Result.objects.filter(student=student_profile).order_by("exam__date", "subject__name")
    return render(request, "core/student_results.html", {"results": results, "student": student_profile})




# @login_required
# def download_results_pdf(request):
#     if not hasattr(request.user, "student_profile"):
#         messages.error(request, "Not authorized to download results.")
#         return redirect("dashboard")

#     student_profile = get_object_or_404(StudentProfile, user=request.user)
#     results = Result.objects.filter(student=student_profile).order_by("exam__date", "subject__name")

#     response = HttpResponse(content_type="application/pdf")
#     response["Content-Disposition"] = f'attachment; filename="{student_profile.user.username}_results.pdf"'

#     p = canvas.Canvas(response, pagesize=letter)
#     width, height = letter

#     p.setFont("Helvetica-Bold", 14)
#     p.drawCentredString(width / 2, height - 50, f"Results for {student_profile.user.get_full_name()}")

#     y = height - 100
#     p.setFont("Helvetica-Bold", 10)
#     p.drawString(50, y, "Exam")
#     p.drawString(150, y, "Subject")
#     p.drawString(300, y, "Midterm")
#     p.drawString(370, y, "Final")
#     p.drawString(430, y, "Total")
#     p.drawString(490, y, "Grade")

#     p.setFont("Helvetica", 10)
#     y -= 20
#     for r in results:
#         p.drawString(50, y, r.exam.title)
#         p.drawString(150, y, r.subject.name)
#         p.drawString(300, y, str(r.midterm_score))
#         p.drawString(370, y, str(r.final_exam_score))
#         p.drawString(430, y, str(r.total_score))
#         p.drawString(490, y, str(r.grade))
#         y -= 20
#         if y < 50:
#             p.showPage()
#             y = height - 100

#     p.showPage()
#     p.save()
#     return response







@login_required
def view_results(request, exam_id=None):
    """
    View results for a specific exam (if exam_id is provided)
    or all exams (if None).
    """
    student_profile = get_object_or_404(StudentProfile, user=request.user)

    if exam_id:
        exam = get_object_or_404(Exam, id=exam_id)
        results = Result.objects.filter(student=student_profile, exam=exam).select_related("subject")
        return render(request, "core/view_results.html", {"exam": exam, "results": results})

    # If no specific exam selected, show all grouped by exam
    all_results = (
        Result.objects.filter(student=student_profile)
        .select_related("exam", "subject")
        .order_by("exam__date", "subject__name")
    )

    exams = {}
    for r in all_results:
        exams.setdefault(r.exam, []).append(r)

    return render(request, "core/view_all_results.html", {"exams": exams})


@login_required
def download_exam_results_pdf(request, exam_id):
    """
    Download PDF for a single exam.
    """
    student_profile = get_object_or_404(StudentProfile, user=request.user)
    exam = get_object_or_404(Exam, id=exam_id)
    results = Result.objects.filter(student=student_profile, exam=exam).select_related("subject")

    if not results.exists():
        messages.warning(request, "No results found for this exam.")
        return redirect("view_results", exam_id=exam.id)

    filename = f"{student_profile.user.username}_{exam.title.replace(' ', '_')}_results.pdf"
    return generate_results_pdf(student_profile, {exam: results}, filename)


@login_required
def download_all_results_pdf(request):
    """
    Download a single PDF that includes all exam results.
    """
    student_profile = get_object_or_404(StudentProfile, user=request.user)
    results = (
        Result.objects.filter(student=student_profile)
        .select_related("exam", "subject")
        .order_by("exam__date", "subject__name")
    )

    if not results.exists():
        messages.warning(request, "No results available to download.")
        return redirect("dashboard")

    exams = {}
    for r in results:
        exams.setdefault(r.exam, []).append(r)

    filename = f"{student_profile.user.username}_all_results.pdf"
    return generate_results_pdf(student_profile, exams, filename)


# === PDF GENERATOR FUNCTION ===
def generate_results_pdf(student_profile, exams_dict, filename):
    """
    Generate a single PDF document for one or multiple exams.
    """
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'

    doc = SimpleDocTemplate(response, pagesize=letter)
    elements = []

    # === Logo ===
    try:
        logo_path = "static/img/logo.ico"
        logo = Image(logo_path, width=80, height=80)
        logo.hAlign = "CENTER"
        elements.append(logo)
    except Exception:
        pass

    # === Header ===
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "title_style",
        parent=styles["Title"],
        fontSize=16,
        textColor=colors.HexColor("#084298"),
        alignment=1,
        spaceAfter=20,
    )
    elements.append(
        Paragraph(
            f"<b>{student_profile.user.get_full_name()}</b><br/>Academic Result Summary",
            title_style,
        )
    )

    # === Info ===
    info_style = ParagraphStyle("info_style", parent=styles["Normal"], fontSize=10, leading=14)
    elements.append(
        Paragraph(
            f"""
            <b>Student ID:</b> {student_profile.user.username}<br/>
            <b>Class:</b> {getattr(student_profile, 'classroom', 'N/A')}<br/>
            <b>Session:</b> {getattr(student_profile, 'session', 'N/A')}
            """,
            info_style,
        )
    )
    elements.append(Spacer(1, 12))

    # === Loop Through Exams ===
    for exam, results in exams_dict.items():
        elements.append(Spacer(1, 10))
        exam_title = Paragraph(f"<b>{exam.title}</b>", styles["Heading3"])
        elements.append(exam_title)
        elements.append(Spacer(1, 6))

        data = [["Subject", "Midterm", "Final", "Total", "Grade", "Remark"]]
        for r in results:
            data.append([
                r.subject.name,
                str(r.midterm_score),
                str(r.final_exam_score),
                str(r.total_score),
                str(r.grade),
                str(r.remark or ""),
            ])

        table = Table(data, colWidths=[120, 60, 60, 60, 60, 80])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#084298")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("BACKGROUND", (0, 1), (-1, -1), colors.whitesmoke),
        ]))
        elements.append(table)

    # === Footer ===
    elements.append(Spacer(1, 20))
    elements.append(
        Paragraph(
            "<b>Generated by Funakpo Academy Portal</b><br/>© 2025 All Rights Reserved",
            ParagraphStyle("footer", alignment=1, fontSize=8, textColor=colors.grey),
        )
    )

    doc.build(elements)
    return response


# -------------------- CLASSROOM MANAGEMENT --------------------
@login_required
@user_passes_test(is_admin)
def classroom_list(request):
    classrooms = ClassRoom.objects.all()
    return render(request, 'core/classroom_list.html', {'classrooms': classrooms})

@login_required
@user_passes_test(is_admin)
def classroom_create(request):
    if request.method == 'POST':
        form = ClassRoomForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Classroom created successfully.")
            return redirect('classroom_list')
        else:
            messages.error(request, "Error creating classroom.")
    else:
        form = ClassRoomForm()
    return render(request, 'core/classroom_form.html', {'form': form})

@login_required
@user_passes_test(is_admin)
def classroom_update(request, pk):
    classroom = get_object_or_404(ClassRoom, pk=pk)
    if request.method == 'POST':
        form = ClassRoomForm(request.POST, instance=classroom)
        if form.is_valid():
            form.save()
            messages.success(request, "Classroom updated successfully.")
            return redirect('classroom_list')
        else:
            messages.error(request, "Error updating classroom.")
    else:
        form = ClassRoomForm(instance=classroom)
    return render(request, 'core/classroom_form.html', {'form': form})

@login_required
@user_passes_test(is_admin)
def classroom_delete(request, pk):
    classroom = get_object_or_404(ClassRoom, pk=pk)
    if request.method == 'POST':
        classroom.delete()
        messages.success(request, "Classroom deleted successfully.")
        return redirect('classroom_list')
    return render(request, 'core/classroom_confirm_delete.html', {'classroom': classroom})

# -------------------- SUBJECT MANAGEMENT --------------------
@login_required
@user_passes_test(is_admin)
def subject_list(request):
    subjects = Subject.objects.all()
    return render(request, "core/subject_list.html", {"subjects": subjects})

@login_required
@user_passes_test(is_admin)
def subject_create(request):
    if request.method == "POST":
        form = SubjectForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Subject created successfully.")
            return redirect("subject_list")
        else:
            messages.error(request, "Error creating subject.")
    else:
        form = SubjectForm()
    return render(request, "core/subject_form.html", {"form": form})

@login_required
@user_passes_test(is_admin)
def subject_update(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    if request.method == "POST":
        form = SubjectForm(request.POST, instance=subject)
        if form.is_valid():
            form.save()
            messages.success(request, "Subject updated successfully.")
            return redirect("subject_list")
        else:
            messages.error(request, "Error updating subject.")
    else:
        form = SubjectForm(instance=subject)
    return render(request, "core/subject_form.html", {"form": form})

@login_required
@user_passes_test(is_admin)
def subject_delete(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    if request.method == "POST":
        subject.delete()
        messages.success(request, "Subject deleted successfully.")
        return redirect("subject_list")
    return render(request, "core/subject_confirm_delete.html", {"subject": subject})

# -------------------- ATTENDANCE --------------------
@login_required
@user_passes_test(is_teacher)
def mark_attendance(request, classroom_id):
    classroom = get_object_or_404(ClassRoom, id=classroom_id)
    students = StudentProfile.objects.filter(classroom=classroom)
    today = timezone.localdate()

    for student in students:
        Attendance.objects.get_or_create(student=student, date=today)

    queryset = Attendance.objects.filter(student__in=students, date=today)

    if request.method == "POST":
        formset = AttendanceFormSet(request.POST, queryset=queryset)
        if formset.is_valid():
            formset.save()
            messages.success(request, "Attendance marked successfully.")
            return redirect("attendance_list")
        else:
            messages.error(request, "Error saving attendance records.")
    else:
        formset = AttendanceFormSet(queryset=queryset)

    return render(request, "core/attendance_bulk_form.html", {
        "classroom": classroom, "formset": formset, "today": today
    })

@login_required
@user_passes_test(is_teacher)
def attendance_list(request):
    records = Attendance.objects.select_related("student__user").order_by("-date")
    return render(request, "core/attendance_list.html", {"records": records})

@login_required
@user_passes_test(is_teacher)
def select_classroom(request):
    classrooms = ClassRoom.objects.all()
    return render(request, "core/select_classroom.html", {"classrooms": classrooms})

# -------------------- ANNOUNCEMENTS --------------------
@login_required
def announcement_list(request):
    role = getattr(request.user, "role", "student")
    announcements = Announcement.objects.filter(visible=True)

    if role == "student":
        announcements = announcements.filter(audience__in=["all", "students"])
    elif role == "teacher":
        announcements = announcements.filter(audience__in=["all", "teachers"])
    elif role == "admin":
        announcements = announcements.filter(audience__in=["all", "admins"])

    return render(request, "core/announcement_list.html", {"announcements": announcements})

@login_required
def announcement_detail(request, pk):
    announcement = get_object_or_404(Announcement, pk=pk, visible=True)
    return render(request, "core/announcement_detail.html", {"announcement": announcement})

@login_required
def announcement_create(request):
    if request.method == "POST":
        form = AnnouncementForm(request.POST)
        if form.is_valid():
            announcement = form.save(commit=False)
            announcement.created_by = request.user
            announcement.save()
            messages.success(request, "Announcement created successfully.")
            return redirect("announcement_list")
        else:
            messages.error(request, "Error creating announcement.")
    else:
        form = AnnouncementForm()
    return render(request, "core/announcement_form.html", {"form": form})
