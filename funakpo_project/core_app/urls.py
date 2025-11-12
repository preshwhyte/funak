from django.urls import path
from . import views
from .views import admin_dashboard, teacher_dashboard, student_dashboard

urlpatterns = [
    path('admin-dashboard/', admin_dashboard, name='admin_dashboard'),
    path('teacher-dashboard/', teacher_dashboard, name='teacher_dashboard'),
    path('student-dashboard/', student_dashboard, name='student_dashboard'),
    #path('enter-result/<int:exam_id>/<int:student_id>/', enter_result, name='enter_result'),


    path('classrooms/', views.classroom_list, name='classroom_list'),
    path('classrooms/add/', views.classroom_create, name='classroom_create'),
    path('classrooms/<int:pk>/edit/', views.classroom_update, name='classroom_update'),
    path('classrooms/<int:pk>/delete/', views.classroom_delete, name='classroom_delete'),
    

    path("subjects/", views.subject_list, name="subject_list"),
    path("subjects/add/", views.subject_create, name="subject_create"),
    path("subjects/<int:pk>/edit/", views.subject_update, name="subject_update"),
    path("subjects/<int:pk>/delete/", views.subject_delete, name="subject_delete"),

    path("attendance/", views.attendance_list, name="attendance_list"),
    path("attendance/select-classroom/", views.select_classroom, name="select_classroom"),
    path("attendance/classroom/<int:classroom_id>/", views.mark_attendance, name="mark_attendance"),


    path("exams/", views.exam_list, name="exam_list"),
    path("exams/create/", views.create_exam, name="create_exam"),
    path("exams/<int:exam_id>/results/", views.view_results, name="view_results"),
   # path("exams/<int:exam_id>/enter/", views.enter_result, name="enter_result"),
    path("exam/<int:exam_id>/enter-results/", views.enter_or_edit_results, name="enter_result"),
    # path("exam/<int:exam_id>/edit/", views.edit_result, name="edit_result"),



    path("announcements/", views.announcement_list, name="announcement_list"),
    path("announcements/<int:pk>/", views.announcement_detail, name="announcement_detail"),
    path("announcements/new/", views.announcement_create, name="announcement_create"),


    path("students/", views.student_list, name="student_list"),
    path("students/<int:pk>/edit/", views.student_edit, name="student_edit"),

    path("teachers/", views.teacher_list, name="teacher_list"),
    path("teachers/<int:pk>/edit/", views.teacher_edit, name="teacher_edit"),


    path("student/results/", views.student_results, name="student_results"),
    
    path("toggle-global-restriction/", views.toggle_global_restriction, name="toggle_global_restriction"),
    path("bulk-toggle-students/", views.bulk_toggle_students, name="bulk_toggle_students"),


    path("promote-all-students/", views.promote_all_students_view, name="promote_all_students"),
    path("promote-students/", views.promote_students_view, name="promote_students"),

    path("results/download/<int:exam_id>/", views.download_exam_results_pdf, name="download_exam_results_pdf"),
    path("results/download-all/", views.download_all_results_pdf, name="download_all_results_pdf"),


    path('results/', views.all_results_by_exam, name='all_results_by_exam'),
    path('results/exam/<int:exam_id>/', views.manage_exam_results, name='manage_exam_results'),
    path('results/edit/<int:result_id>/', views.edit_result, name='edit_result'),


]
