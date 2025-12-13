from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('register/', views.register_student, name='register'),

    # Renamed URL for the PDF
    path('download-slip/<int:student_id>/', views.generate_registration_slip, name='download_ticket'),

    path('download-receipt/<int:student_id>/', views.generate_payment_slip, name='download_slip'),
    path('login/', views.admin_login_view, name='admin_login'),
    path('secure-verify/', views.admin_verify_view, name='admin_verify'),
    path('dashboard/', views.student_list_view, name='dashboard'),
    path('edit-student/<int:student_id>/', views.student_edit_view, name='edit_student'),
    path('delete-student/<int:student_id>/', views.student_delete_view, name='delete_student'),
    path('logout/', views.logout_view, name='logout'),
]