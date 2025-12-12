from django.contrib import admin
from django.http import HttpResponse
import csv
from .models import Student

def export_csv(modeladmin, request, queryset):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="students.csv"'
    writer = csv.writer(response)
    writer.writerow(['Name', 'Class', 'Phone', 'Subject', 'School'])
    for obj in queryset:
        writer.writerow([obj.name, obj.student_class, obj.phone_number, obj.subject, obj.school_name])
    return response

class StudentAdmin(admin.ModelAdmin):
    list_display = ('name', 'student_class', 'phone_number')
    actions = [export_csv]

admin.site.register(Student, StudentAdmin)