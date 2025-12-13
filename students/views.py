from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.conf import settings
from django.db.models import Q
from .forms import RegistrationForm
from .models import Student
from twilio.rest import Client
import random
import os
from datetime import datetime  # Needed for Payment Date

# --- PDF & QR CODE LIBRARIES ---
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
import qrcode


# 1. HOME
def home_view(request):
    total_count = Student.objects.count()
    return render(request, 'home.html', {'total_count': total_count})


# 2. REGISTER
def register_student(request):
    success = False
    already_registered = False
    new_student_id = None

    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        phone = request.POST.get('phone_number')

        if Student.objects.filter(phone_number=phone).exists():
            already_registered = True
        elif form.is_valid():
            student = form.save()
            new_student_id = student.id

            # --- SMS LOGIC ---
            account_sid = 'ACe5b695861119e2cba5cf6926f4eb3cc8'
            auth_token = '4711a89369c4c26c237c5a9ea423df96'
            twilio_number = '+16814196146'

            try:
                client = Client(account_sid, auth_token)
                to_number = student.phone_number.strip()
                if not to_number.startswith('+'): to_number = '+91' + to_number
                client.messages.create(
                    body=f"Dear {student.name}, Registration Confirmed! Venue: MUM HSS VADAKARA.",
                    from_=twilio_number, to=to_number
                )
            except:
                pass

            success = True
            form = RegistrationForm()
    else:
        form = RegistrationForm()

    total_count = Student.objects.count()
    return render(request, 'register.html', {
        'form': form, 'success': success, 'already_registered': already_registered,
        'total_count': total_count, 'new_student_id': new_student_id
    })


# 3. GENERATE REGISTRATION SLIP (Renamed from Hall Ticket)
def generate_registration_slip(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="RegistrationSlip_{student.name}.pdf"'

    p = canvas.Canvas(response, pagesize=A4)
    width, height = A4
    static_path = os.path.join(settings.BASE_DIR, 'students/static')
    logo_path = os.path.join(static_path, 'logo.png')
    sign_path = os.path.join(static_path, 'sign.png')

    try:
        p.drawImage(logo_path, 40, height - 130, width=100, height=100, mask='auto')
    except:
        pass

    p.setFont("Helvetica-Bold", 30)
    p.drawCentredString(width / 2 + 30, height - 90, "EXCELLENCY 2026")

    # NEW TITLE
    p.setFont("Helvetica-Bold", 18)
    p.drawCentredString(width / 2 + 30, height - 120, "REGISTRATION SLIP")

    p.setFont("Helvetica", 12)
    p.drawCentredString(width / 2 + 30, height - 140, "Venue: MUM HSS VADAKARA")
    p.setLineWidth(2)
    p.line(40, height - 150, width - 40, height - 150)

    p.setFont("Helvetica", 18)
    text_x, text_y, gap = 60, height - 230, 45
    p.drawString(text_x, text_y, f"Name        :  {student.name}")
    p.drawString(text_x, text_y - gap, f"Class         :  {student.student_class}")
    p.drawString(text_x, text_y - gap * 2, f"Subject     :  {student.subject}")
    p.drawString(text_x, text_y - gap * 3, f"Phone       :  {student.phone_number}")
    p.drawString(text_x, text_y - gap * 4, f"School      :  {student.school_name}")
    p.drawString(text_x, text_y - gap * 5, f"Place        :  {student.place}")

    # QR Code
    qr = qrcode.QRCode(box_size=10, border=4)
    qr.add_data(f"ID: {student.id}\nName: {student.name}")
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img.save(f"temp_{student.id}.png")
    p.drawImage(f"temp_{student.id}.png", width - 200, text_y - 80, width=160, height=160)
    os.remove(f"temp_{student.id}.png")

    try:
        p.drawImage(sign_path, width - 200, 120, width=120, height=60, mask='auto')
        p.setFont("Helvetica-Oblique", 10)
        p.drawString(width - 190, 110, "Authorized Signatory")
    except:
        pass

    p.showPage()
    p.save()
    return response


# 4. PAYMENT RECEIPT
def generate_payment_slip(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Receipt_{student.name}.pdf"'
    p = canvas.Canvas(response, pagesize=A4)
    width, height = A4

    p.setFont("Helvetica-Bold", 24)
    p.drawCentredString(width / 2, height - 80, "PAYMENT RECEIPT")
    p.setFont("Helvetica", 12)
    p.drawCentredString(width / 2, height - 100, "Excellency 2026 - MUM HSS")
    p.line(50, height - 120, width - 50, height - 120)
    p.rect(50, height - 400, width - 100, 250)

    p.setFont("Helvetica", 14)
    start_y, gap = height - 160, 30
    p.drawString(70, start_y, f"Date: {datetime.now().strftime('%Y-%m-%d')}")
    p.drawString(70, start_y - gap, f"Student: {student.name}")
    p.drawString(70, start_y - gap * 2, f"Phone: {student.phone_number}")
    p.drawString(70, start_y - gap * 3, f"Class: {student.student_class}")

    ref = student.payment_reference if student.payment_reference else "Not Provided"
    p.setFont("Helvetica-Bold", 14)
    p.drawString(70, start_y - gap * 5, f"Ref ID: {ref}")

    p.showPage()
    p.save()
    return response


# 5. ADMIN LOGIN
def admin_login_view(request):
    error = None
    role = request.GET.get('role', 'Secure')
    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        user = authenticate(username=u, password=p)
        if user and user.is_staff:
            if user.is_superuser:
                otp = random.randint(1000, 9999)
                request.session['admin_otp'] = str(otp)
                request.session['pending_user_id'] = user.id
                print(f"--- OTP SENT: {otp} ---")  # Check terminal for OTP
                return redirect('admin_verify')
            else:
                login(request, user)
                return redirect('dashboard')
        error = "Invalid Credentials"
    return render(request, 'admin_login.html', {'error': error, 'role_title': role})


# 6. VERIFY OTP
def admin_verify_view(request):
    error = None
    if request.method == 'POST':
        if request.POST.get('otp') == request.session.get('admin_otp'):
            user = User.objects.get(id=request.session.get('pending_user_id'))
            login(request, user)
            return redirect('dashboard')
        error = "Wrong OTP!"
    return render(request, 'admin_verify.html', {'error': error})


# 7. DASHBOARD
@login_required
def student_list_view(request):
    if not request.user.is_staff: return redirect('home')
    query = request.GET.get('q')
    if query:
        students = Student.objects.filter(Q(name__icontains=query) | Q(phone_number__icontains=query)).order_by('-id')
    else:
        students = Student.objects.all().order_by('-id')
    return render(request, 'dashboard.html',
                  {'students': students, 'total_count': students.count(), 'is_superuser': request.user.is_superuser})


# 8. EDIT STUDENT
@login_required
def student_edit_view(request, student_id):
    if not request.user.is_staff: return redirect('home')
    student = get_object_or_404(Student, id=student_id)
    if request.method == 'POST':
        form = RegistrationForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = RegistrationForm(instance=student)
    return render(request, 'edit_student.html', {'form': form, 'student': student})


# 9. DELETE STUDENT
@login_required
def student_delete_view(request, student_id):
    if not request.user.is_superuser: return redirect('dashboard')
    get_object_or_404(Student, id=student_id).delete()
    return redirect('dashboard')


# 10. LOGOUT
def logout_view(request):
    logout(request)
    return redirect('home')