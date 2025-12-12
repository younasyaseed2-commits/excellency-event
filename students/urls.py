from django.urls import path
from . import views

urlpatterns = [
    # Main Pages
    path('', views.home_view, name='home'),
    path('register/', views.register_student, name='register'),
    path('download-ticket/<int:student_id>/', views.generate_hall_ticket, name='download_ticket'),

    # Auth & Logout
    path('secure-login/', views.admin_login_view, name='admin_login'),
    path('secure-verify/', views.admin_verify_view, name='admin_verify'),
    path('logout/', views.logout_view, name='logout'),  # <--- New Logout URL

    # Dashboard Management
    path('dashboard/', views.student_list_view, name='dashboard'),
    path('edit-student/<int:student_id>/', views.student_edit_view, name='edit_student'),
    path('delete-student/<int:student_id>/', views.student_delete_view, name='delete_student'),
]