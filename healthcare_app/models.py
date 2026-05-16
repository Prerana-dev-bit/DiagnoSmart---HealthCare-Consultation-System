# models.py
from decimal import Decimal

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.timezone import now
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.validators import FileExtensionValidator

# ---------------- CUSTOM USER ----------------
class User(AbstractUser):
    USER_TYPE_CHOICES = (
('patient', 'Patient'),
        ('doctor', 'Doctor'),
        ('admin', 'Admin'),
    )

    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES, default='patient')
    
    is_doctor_approved = models.BooleanField(default=False, help_text="Admin approval required for doctors")
    doctor_license = models.FileField(
        upload_to='licenses/',
        null=True,
        blank=True,
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'jpg', 'jpeg', 'png'])],
        help_text="Upload PDF/JPG/PNG license (max 5MB)"
    )

    class Meta:
        ordering = ['username']

    def __str__(self):
        return self.username


# ---------------- DOCTOR PROFILE ----------------
class DoctorProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    specialization = models.CharField(max_length=100, default="General")
    experience = models.PositiveIntegerField(null=True, blank=True)
    contact_number = models.CharField(max_length=15, blank=True)
    profile_image = models.ImageField(upload_to="profile_images/doctors/", null=True, blank=True)

    def __str__(self):
        return f"Dr. {self.user.username}"





# ---------------- PATIENT PROFILE ----------------
class PatientProfile(models.Model):
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
        ('Prefer not to say', 'Prefer not to say'),
    ]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    age = models.PositiveIntegerField(default = 0, null=True, blank=True)
    gender = models.CharField(max_length=20, choices=GENDER_CHOICES, default="Prefer not to say")
    contact_number = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True, null=True)
    profile_image = models.ImageField(upload_to='profiles/', blank=True, null=True)

    def __str__(self):
        return self.user.username


# ---------------- MEDICAL HISTORY ----------------
class MedicalHistory(models.Model):
    patient = models.OneToOneField(PatientProfile, on_delete=models.CASCADE, related_name="medical_history")
    medical_conditions = models.TextField(blank=True)
    allergies = models.TextField(blank=True)
    medications = models.TextField(blank=True)
    surgeries = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)



# ---------------- PREDICTION HISTORY ----------------
# Prediction History
class PredictionHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    symptoms = models.TextField()
    predicted_disease = models.CharField(max_length=255)
    prediction_date = models.DateTimeField(default=now)

    def __str__(self):
        return f"{self.user.username} - {self.predicted_disease} ({self.prediction_date})"


# raiting
class Testimonial(models.Model):
    patient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="testimonials"
    )
    feedback = models.TextField()
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])  # Rating from 1 to 5
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.patient.username} - {self.rating}⭐"


# Appointment
User = get_user_model()

class Appointment(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
    )

    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name="patient_appointments")
    doctor = models.ForeignKey(User, on_delete=models.CASCADE, related_name="doctor_appointments")
    date = models.DateField()
    time = models.TimeField()
    reason = models.TextField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(default=now)

    def __str__(self):
        return f"Appointment with Dr. {self.doctor.username} on {self.date} at {self.time}"




# history
class HealthPredictionHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    age = models.IntegerField()
    bmi = models.FloatField()
    blood_pressure = models.CharField(max_length=10)
    heart_rate = models.IntegerField()
    blood_sugar = models.FloatField()
    cholesterol = models.FloatField()
    predicted_health_condition = models.CharField(max_length=255)
    health_risk = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.predicted_health_condition} ({self.created_at.strftime('%Y-%m-%d')})"




class PatientHistory(models.Model):
    patient = models.OneToOneField(User,on_delete=models.CASCADE)
    medical_conditions = models.TextField(blank=True,null=True)
    allergies = models.TextField(blank=True,null=True)
    medications = models.TextField(blank=True,null=True)
    surgeries = models.TextField(blank=True,null=True)
    created_at = models.DateTimeField(default=now)

    def __str__(self):
        return f"Medical History of{self.patient.username}"
    
class PatientReport(models.Model):
    patient = models.ForeignKey(User, on_delete=models.CASCADE)
    report_name = models.CharField(max_length=255)
    report_pdf = models.FileField(upload_to="reports/pdfs/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.report_name} - {self.patient.username}"
    

class Prescription(models.Model):
    doctor = models.ForeignKey(User,on_delete=models.CASCADE,related_name="doctor_prescriptions")
    patient = models.ForeignKey(User,on_delete=models.CASCADE,related_name="patient_prescriptions")
    diagnosis = models.TextField()
    prescribed_medicines = models.TextField()
    additional_notes = models.TextField(blank=True,null=True)
    date_issued = models.DateTimeField(default=now)

    def __str__(self):
        return f"prescription for {self.patient.username} by Dr. {self.doctor.username}"
    
class Message(models.Model):
    appointment = models.ForeignKey(Appointment,related_name='messages',on_delete=models.CASCADE)
    sender = models.ForeignKey(User,on_delete=models.CASCADE)
    content = models.TextField(blank=True)
    image = models.ImageField(upload_to='message_images/',blank=True,null=True,validators=[FileExtensionValidator(['jpg','jpeg','png'])])
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ['timestamp']


# ---------------- MEDICINE MODEL ----------------
class Medicine(models.Model):
    """
    Medicine model to store pharmaceutical products.
    Fields match the CSV structure: disease_medicine.csv
    """
    generic_name = models.CharField(max_length=255, help_text="Generic name of the medicine")
    brand_name = models.CharField(max_length=255, help_text="Brand name of the medicine")
    description = models.TextField(help_text="Description/indication of the medicine")
    price = models.DecimalField(max_digits=10, decimal_places=2, help_text="Price in local currency")
    stock = models.PositiveIntegerField(default=0, help_text="Available stock quantity")
    image = models.ImageField(upload_to='medicine_images/', blank=True, null=True, help_text="Upload medicine image")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['generic_name']
        verbose_name_plural = "Medicines"

    def __str__(self):
        return f"{self.generic_name} ({self.brand_name})"

    @property
    def is_in_stock(self):
        """Check if medicine is available in stock"""
        return self.stock > 0


# ---------------- CART MODEL ----------------
class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def total_price(self):
        return self.quantity * self.medicine.price

    def __str__(self):
        return f"{self.user.username} - {self.medicine.generic_name} ({self.quantity})"

    class Meta:
        unique_together = ('user', 'medicine')


# ---------------- ORDER MODEL ----------------
class Order(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('shipped', 'Shipped'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE, null=True, blank=True)
    quantity = models.PositiveIntegerField(default=1, null=True, blank=True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    order_date = models.DateTimeField(default=now)

    def __str__(self):
        if self.medicine:
            return f"Order {self.id} - {self.user.username} ({self.medicine.generic_name})"
        return f"Order {self.id} - {self.user.username}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    # Price freeze at order time
    price = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))

    @property
    def total_price(self):
        return self.quantity * self.price

    def __str__(self):
        return f"{self.medicine.generic_name} - {self.quantity}"


class ChatPermission(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    can_access_health_records = models.BooleanField(default=False)
    granted_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        status = 'Yes' if self.can_access_health_records else 'No'
        return f"{self.user.username} - Health Records Access: {status}"

class ChatMessage(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_messages')
    content = models.TextField()
    is_ai = models.BooleanField()
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['timestamp']
    
    def __str__(self):
        sender = "AI" if self.is_ai else self.user.username
        return f"{sender}: {self.content[:50]}..."

