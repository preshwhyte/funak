from django.urls import path
from .views import contact,news,courses,about,login_view, logout_view, register_view, profile_view, index,profile_update_section_view
from django.contrib.auth import views as auth_views
from . import views


urlpatterns = [
    path('', index, name='index'),
    path('about/', about, name='about'),
    path('news/', news, name='news'),
    path('courses/', courses, name='courses'),
    
    path('contact/', contact, name='contact'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('register/', register_view, name='register'),
    path('profile/', profile_view, name='profile'),
    path("profile/update/", profile_update_section_view, name="profile_update_section"),
    path('send_email/', views.send_email_view, name='send_email'),

        # Forgot Password (Reset)
    path('password-reset/', 
         auth_views.PasswordResetView.as_view(template_name='auth/password_reset.html'), 
         name='password_reset'),
    path('password-reset/done/', 
         auth_views.PasswordResetDoneView.as_view(template_name='auth/password_reset_done.html'), 
         name='password_reset_done'),
    path('password-reset-confirm/<uidb64>/<token>/',
         auth_views.PasswordResetConfirmView.as_view(template_name='auth/password_reset_confirm.html'), 
         name='password_reset_confirm'),
    path('password-reset-complete/',
         auth_views.PasswordResetCompleteView.as_view(template_name='auth/password_reset_complete.html'), 
         name='password_reset_complete'),

             # Change Password (Only for logged-in users)
    path('password-change/', 
         auth_views.PasswordChangeView.as_view(template_name='auth/password_change.html'), 
         name='password_change'),
    path('password-change/done/', 
         auth_views.PasswordChangeDoneView.as_view(template_name='auth/password_change_done.html'), 
         name='password_change_done'),


    path("news-events/", views.news_event_list, name="news_event_list"),
    path("news-events/<int:pk>/", views.news_event_detail, name="news_event_detail"),
    path("news-events/new/", views.news_event_create, name="news_event_create"),
    path("news-events/<int:pk>/edit/", views.news_event_edit, name="news_event_edit"),
    path("news-events/<int:pk>/delete/", views.news_event_delete, name="news_event_delete"),

   
    path("team/", views.team_list, name="team_list"),
    path("team/add/", views.team_create, name="team_create"),
    path("team/<int:pk>/edit/", views.team_edit, name="team_edit"),


    path("gallery/", views.gallery_list, name="gallery_list"),
    path("gallery/add/", views.gallery_create, name="gallery_create"),
    path("gallery/<int:pk>/edit/", views.gallery_edit, name="gallery_edit"),


    
path("appointment/success/", views.appointment_success, name="appointment_success"),
path("appointment/csv/", views.appointment_csv, name="appointment_csv"),

]