from django.db import models

class Student(models.Model):
    CLASS_CHOICES = [
        ('SSLC', 'SSLC'),
        ('Plus One', 'Plus One'),
        ('Plus Two', 'Plus Two'),
    ]
    GENDER_CHOICES = [('Male', 'Male'), ('Female', 'Female')]

    name = models.CharField(max_length=100)
    student_class = models.CharField(max_length=20, choices=CLASS_CHOICES)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    phone_number = models.CharField(max_length=15)
    subject = models.CharField(max_length=50)
    school_name = models.CharField(max_length=200)
    place = models.CharField(max_length=100)
    registered_at = models.DateTimeField(auto_now_add=True)

    # --- NEW FIELD FOR PAYMENT ---
    payment_reference = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="Transaction ID"
    )

    def __str__(self):
        return self.name