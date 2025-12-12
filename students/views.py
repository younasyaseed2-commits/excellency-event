from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout  # <--- Added logout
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

# --- PDF & QR CODE LIBRARIES ---
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
import qrcode


# ==========================================
# 1. HOME PAGE VIEW
# ==========================================
def home_view(request):
    total_count = Student.objects.count()
    return render(request, 'home.html', {'total_count': total_count})


# ==========================================
# 2. REGISTRATION FORM VIEW
# ==========================================
def register_student(request):
    success = False
    already_registered = False
    new_student_id = None

    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        phone_input = request.POST.get('phone_number')

        if Student.objects.filter(phone_number=phone_input).exists():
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
                if not to_number.startswith('+'):
                    to_number = '+91' + to_number

                client.messages.create(
                    body=f"Dear {student.name}, Registration Confirmed! Venue: MUM HSS VADAKARA.",
                    from_=twilio_number,
                    to=to_number
                )
            except Exception as e:
                print(f"SMS Failed: {e}")

            success = True
            form = RegistrationForm()

    else:
        form = RegistrationForm()

    total_count = Student.objects.count()

    return render(request, 'register.html', {
        'form': form,
        'success': success,
        'already_registered': already_registered,
        'total_count': total_count,
        'new_student_id': new_student_id
    })


# ==========================================
# 3. GENERATE PDF HALL TICKET (FIXED QR)
# ==========================================
def generate_hall_ticket(request, student_id):
    student = get_object_or_404(Student, id=student_id)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="HallTicket_{student.name}.pdf"'

    p = canvas.Canvas(response, pagesize=A4)
    width, height = A4

    static_path = os.path.join(settings.BASE_DIR, 'students/static')
    logo_path = os.path.join(static_path, 'logo.png')
    sign_path = os.path.join(static_path, 'sign.png')

    # --- HEADER ---
    try:
        p.drawImage(logo_path, 40, height - 130, width=100, height=100, mask='auto')
    except:
        pass

    p.setFont("Helvetica-Bold", 30)
    p.drawCentredString(width / 2 + 30, height - 90, "EXCELLENCY 2026")
    p.setFont("Helvetica", 12)
    p.drawCentredString(width / 2 + 30, height - 115, "Venue: MUM HSS VADAKARA")
    p.setLineWidth(2)
    p.line(40, height - 140, width - 40, height - 140)

    # --- STUDENT DETAILS ---
    p.setFont("Helvetica", 18)
    text_x = 60
    text_y = height - 220
    line_gap = 45

    p.drawString(text_x, text_y,                f"Name        :  {student.name}")
    p.drawString(text_x, text_y - line_gap,     f"Class         :  {student.student_class}")
    p.drawString(text_x, text_y - (line_gap*2), f"Subject     :  {student.subject}")
    p.drawString(text_x, text_y - (line_gap*3), f"Phone       :  {student.phone_number}")
    p.drawString(text_x, text_y - (line_gap*4), f"School      :  {student.school_name}")
    p.drawString(text_x, text_y - (line_gap*5), f"Place        :  {student.place}")

    # --- ROBUST QR CODE GENERATION ---
    # We construct the data string carefully
    qr_data = f"ID: {student.id}\nName: {student.name}\nClass: {student.student_class}\nPhone: {student.phone_number}"

    # 1. Create a QR Code Object with specific settings
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H, # High error correction
        box_size=10,
        border=4, # Thick white border (Critical for scanning)
    )
    qr.add_data(qr_data)
    qr.make(fit=True)

    # 2. Create an image with a specific white background
    img = qr.make_image(fill_color="black", back_color="white")

    # 3. Save to temp file
    qr_path = f"temp_qr_{student.id}.png"
    img.save(qr_path)

    # 4. Draw on PDF (NO MASK - we need the white background)
    p.drawImage(qr_path, width - 200, text_y - 80, width=160, height=160)

    # 5. Cleanup
    os.remove(qr_path)

    # --- SIGNATURE & FOOTER ---
    try:
        p.drawImage(sign_path, width - 200, 120, width=120, height=60, mask='auto')
        p.setFont("Helvetica-Oblique", 10)
        p.drawString(width - 190, 110, "Authorized Signatory")
    except:
        p.setFont("Helvetica-Oblique", 10)
        p.drawString(width - 190, 110, "(Sign Missing)")

    p.setFont("Helvetica-Bold", 12)
    p.drawCentredString(width / 2, 60, "Exam Date: February 01, 2026")
    p.setFont("Helvetica", 9)
    p.drawCentredString(width / 2, 40, "Generated by Thwaiba Technologies")

    p.showPage()
    p.save()
    return response

# ==========================================
# 4. ADMIN LOGIN VIEW (Updated for Button Titles)
# ==========================================
def admin_login_view(request):
    error = None

    # Check if user clicked 'Staff' or 'Admin' button
    role_title = request.GET.get('role', 'Secure')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(username=username, password=password)

        if user is not None and user.is_staff:

            # IF SUPERUSER (YOU) -> SEND OTP
            if user.is_superuser:
                otp = random.randint(1000, 9999)
                request.session['admin_otp'] = str(otp)
                request.session['pending_user_id'] = user.id

                MY_ADMIN_PHONE = "+919895399642"
                account_sid = 'ACe5b695861119e2cba5cf6926f4eb3cc8'
                auth_token = '4711a89369c4c26c237c5a9ea423df96'
                twilio_number = '+16814196146'

                try:
                    client = Client(account_sid, auth_token)
                    client.messages.create(body=f"Admin OTP: {otp}", from_=twilio_number, to=MY_ADMIN_PHONE)
                    print(f"--- OTP SENT: {otp} ---")
                    return redirect('admin_verify')
                except:
                    print(f"--- SMS FAILED. OTP: {otp} ---")
                    error = "SMS Failed. Check Terminal."

            # IF ASSISTANT -> DIRECT DASHBOARD
            else:
                login(request, user)
                return redirect('dashboard')
        else:
            error = "Invalid Credentials or No Access Permission"

    return render(request, 'admin_login.html', {'error': error, 'role_title': role_title})

# ==========================================
# 5. ADMIN VERIFY VIEW
# ==========================================
def admin_verify_view(request):
    error = None
    if request.method == 'POST':
        entered_otp = request.POST.get('otp')
        saved_otp = request.session.get('admin_otp')
        user_id = request.session.get('pending_user_id')

        if saved_otp and entered_otp == saved_otp:
            user = User.objects.get(id=user_id)
            login(request, user)
            request.session.pop('admin_otp', None)
            request.session.pop('pending_user_id', None)
            return redirect('dashboard')
        else:
            error = "Wrong OTP!"
    return render(request, 'admin_verify.html', {'error': error})


# ==========================================
# 6. DASHBOARD (List Students)
# ==========================================
@login_required
def student_list_view(request):
    if not request.user.is_staff:
        return redirect('home')

    query = request.GET.get('q')
    if query:
        students = Student.objects.filter(
            Q(name__icontains=query) | Q(phone_number__icontains=query)
        ).order_by('-id')
    else:
        students = Student.objects.all().order_by('-id')

    total_count = students.count()
    return render(request, 'dashboard.html', {
        'students': students,
        'total_count': total_count,
        'is_superuser': request.user.is_superuser
    })


# ==========================================
# 7. EDIT STUDENT
# ==========================================
@login_required
def student_edit_view(request, student_id):
    if not request.user.is_staff:
        return redirect('home')

    student = get_object_or_404(Student, id=student_id)

    if request.method == 'POST':
        form = RegistrationForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = RegistrationForm(instance=student)

    return render(request, 'edit_student.html', {'form': form, 'student': student})


# ==========================================
# 8. DELETE STUDENT (Superuser Only)
# ==========================================
@login_required
def student_delete_view(request, student_id):
    if not request.user.is_superuser:
        return redirect('dashboard')

    student = get_object_or_404(Student, id=student_id)
    student.delete()
    return redirect('dashboard')


# ==========================================
# 9. LOGOUT VIEW
# ==========================================
def logout_view(request):
    logout(request)
    return redirect('home')
account_sid = os.environ.get('TWILIO_ACCOUNT_SID')
auth_token = os.environ.get('TWILIO_AUTH_TOKEN')