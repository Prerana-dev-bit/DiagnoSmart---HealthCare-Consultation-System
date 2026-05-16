import base64
from io import BytesIO
import os
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from matplotlib import pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from django.utils.timezone import now
from django.utils import timezone
import matplotlib
import json
from django.template.loader import render_to_string
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
import pickle
import numpy as np
import os
from django.conf import settings

# ML Health Prediction Imports
import pickle
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder

from . import ml_utils





from .models import (
    PatientHistory,
    PatientReport,
    User,
    DoctorProfile,
    PatientProfile,
    MedicalHistory,
    PredictionHistory,
    Appointment,
    Prescription,
    Testimonial,
    HealthPredictionHistory,
    Message,
    Medicine

)

from .forms import (
    AppointmentForm,
    HealthPredictionForm,
    MessageForm,
    PatientHistoryForm,
    PatientReportForm,
    PrescriptionForm,
    SymptomForm,
    UserRegisterForm,
    PatientProfileForm,
    MedicalHistoryForm,
    TestimonialForm,
    DoctorProfileForm,
    HealthPredictionForm,

    # SymptomForm,
)
# ML models integrated directly into Django


# ✅ Path to the CSV file
CSV_FILE_PATH = os.path.join(settings.BASE_DIR, 'healthcare_app', 'static', 'data', 'disease_data.csv')

# Health risk model paths
MODEL_PATH = os.path.join(settings.BASE_DIR, 'healthcare_app', 'health_risk_model', 'healthcare_app', 'health_risk_model', 'health_model.pkl')
ENCODER_PATH = os.path.join(settings.BASE_DIR, 'healthcare_app', 'health_risk_model', 'healthcare_app', 'health_risk_model', 'label_encoder.pkl')
# ---------------- HOME ----------------
def home(request):
    doctors = DoctorProfile.objects.select_related('user').all()
    testimonials = Testimonial.objects.all().order_by('-created_at')[:5]  # Fetch latest 5 testimonials

    # Fetch the DoctorProfile for the logged-in user if they are a doctor
    doctor_profile = None
    if request.user.is_authenticated and request.user.user_type == "doctor":
        try:
            doctor_profile = DoctorProfile.objects.get(user=request.user)
        except DoctorProfile.DoesNotExist:
            pass  # Handle the case where the doctor profile doesn't exist

    return render(request, "healthcare_app/home.html", {
        "doctors": doctors,
        "testimonials": testimonials,
        "doctor_profile": doctor_profile,  # Add doctor_profile to context
    })


    


# ---------------- REGISTER ----------------
def register(request):
    if request.method == "POST":
        form = UserRegisterForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save(commit=False)
            
            # Set doctor-specific fields
            if user.user_type == "doctor":
                user.is_doctor_approved = False
                user.doctor_license = form.cleaned_data['doctor_license']
            
            user.save()  # Now user.pk exists
            
            # Create profiles AFTER user.save()
            try:
                if user.user_type == "doctor":
                    DoctorProfile.objects.get_or_create(user=user)
                elif user.user_type != "admin":
                    patient_profile, _ = PatientProfile.objects.get_or_create(user=user)
                    MedicalHistory.objects.get_or_create(patient=patient_profile)
            except Exception as e:
                user.delete()  # Rollback on profile creation failure
                form.add_error(None, f"Registration failed: {str(e)}")
                return render(request, "healthcare_app/register.html", {"form": form})
            
            login(request, user)
            
            if user.user_type == "doctor":
                messages.info(request, "Doctor account created successfully! Awaiting admin approval.")
                return redirect("doctor_dashboard")  # dashboard handles pending render
            return redirect("home")
    else:
        form = UserRegisterForm()

    return render(request, "healthcare_app/register.html", {"form": form})


# ---------------- LOGIN ----------------
def user_login(request):
    if request.method == "POST":
        user = authenticate(
            request,
            username=request.POST.get("username"),
            password=request.POST.get("password")
        )
        if user:
            login(request, user)
            if user.is_superuser or user.user_type == 'admin':
                return redirect("admin_dashboard")
            elif user.user_type == "doctor":
                return redirect("doctor_dashboard")
            else:
                return redirect("patient_dashboard")

        messages.error(request, "Invalid username or password")

    return render(request, "healthcare_app/login.html")


# ---------------- LOGOUT ----------------
def user_logout(request):
    logout(request)
    return redirect("login")


# Dashboard View (Redirects based on User Type)
@login_required
def dashboard(request):
    if request.user.is_superuser or request.user.user_type == 'admin':
        return redirect('admin_dashboard')
    elif request.user.user_type == 'doctor':
        return redirect('doctor_dashboard')
    else:
        return redirect('patient_dashboard')

# ---------------- LIFESTYLE RECOMMENDATIONS DICTIONARY ----------------
# Using lowercase keys for case-insensitive matching
LIFESTYLE_RECOMMENDATIONS = {
    "diabetes": {
        "yoga": ["Surya Namaskar", "Pranayama", "Ardha Matsyendrasana"],
        "diet": ["Oats", "Green Vegetables", "Brown Rice"],
        "avoid": ["Sugar", "White Bread", "Soft Drinks"]
    },
    "hypertension": {
        "yoga": ["Anulom Vilom", "Shavasana", "Vajrasana"],
        "diet": ["Low Sodium Food", "Fruits", "Leafy Vegetables"],
        "avoid": ["Salt", "Processed Food"]
    },
    "pcos": {
        "yoga": ["Bhujangasana", "Setu Bandhasana", "Kapalbhati"],
        "diet": ["High Fiber Food", "Protein Rich Food"],
        "avoid": ["Junk Food", "Sugary Items"]
    },
    "bronchial asthma": {
        "yoga": ["Pranayama", "Bhujangasana", "Dhanurasana"],
        "diet": ["Vitamin C Rich Food", "Omega-3 Fatty Acids", "Honey"],
        "avoid": ["Dust", "Cold Air", "Dairy Products"]
    },
    "asthma": {
        "yoga": ["Pranayama", "Bhujangasana", "Dhanurasana"],
        "diet": ["Vitamin C Rich Food", "Omega-3 Fatty Acids", "Honey"],
        "avoid": ["Dust", "Cold Air", "Dairy Products"]
    },
    "heart attack": {
        "yoga": ["Anulom Vilom", "Pranayama", "Makarasana"],
        "diet": ["Whole Grains", "Fish", "Green Leafy Vegetables"],
        "avoid": ["Trans Fat", "Red Meat", "Sodium"]
    },
    "arthritis": {
        "yoga": ["Vrikshasana", "Trikonasana", "Balasana"],
        "diet": ["Omega-3 Rich Food", "Turmeric", "Ginger"],
        "avoid": ["Processed Sugar", "Fried Food", "Red Meat"]
    },
    "hyperthyroidism": {
        "yoga": ["Sarvangasana", "Halasana", "Pavanmuktasana"],
        "diet": ["Iodine Rich Food", "Selenium", "Zinc"],
        "avoid": ["Soy Products", "Processed Foods", "Caffeine"]
    },
    "hypothyroidism": {
        "yoga": ["Sarvangasana", "Halasana", "Pavanmuktasana"],
        "diet": ["Iodine Rich Food", "Selenium", "Zinc"],
        "avoid": ["Soy Products", "Processed Foods", "Caffeine"]
    },
    "thyroid": {
        "yoga": ["Sarvangasana", "Halasana", "Pavanmuktasana"],
        "diet": ["Iodine Rich Food", "Selenium", "Zinc"],
        "avoid": ["Soy Products", "Processed Foods", "Caffeine"]
    },
    "migraine": {
        "yoga": ["Balasana", "Paschimottanasana", "Shavasana"],
        "diet": ["Magnesium Rich Food", "Riboflavin", "Hydration"],
        "avoid": ["Caffeine", "Alcohol", "Processed Meats"]
    },
    "depression": {
        "yoga": ["Surya Namaskar", "Baddha Konasana", "Shavasana"],
        "diet": ["Omega-3 Fatty Acids", "Vitamin D", "Complex Carbs"],
        "avoid": ["Sugar", "Processed Food", "Alcohol"]
    },
    "anxiety": {
        "yoga": ["Anulom Vilom", "Nadi Shodhana", "Shavasana"],
        "diet": ["Chamomile Tea", "Magnesium Rich Food", "Avocados"],
        "avoid": ["Caffeine", "Sugar", "Energy Drinks"]
    },
    "acne": {
        "yoga": ["Sarvangasana", "Bhujangasana", "Balasana"],
        "diet": ["Water", "Fruits", "Green Vegetables"],
        "avoid": ["Junk Food", "Dairy", "Sugary Items"]
    },
    "common cold": {
        "yoga": ["Kapalbhati", "Bhastrika", "Anulom Vilom"],
        "diet": ["Warm Water", "Ginger Tea", "Honey"],
        "avoid": ["Dairy", "Fried Food", "Cold Beverages"]
    },
    "covid": {
        "yoga": ["Pranayama", "Bhujangasana", "Shavasana"],
        "diet": ["Vitamin C", "Hydration", "Protein Rich Food"],
        "avoid": ["Processed Food", "Sugar", "Alcohol"]
    },
    "fever": {
        "yoga": ["Shavasana", "Pranayama", "Balasana"],
        "diet": ["Light Soup", "Fruits", "Hydration"],
        "avoid": ["Heavy Food", "Spicy Food", "Dairy"]
    },
    "jaundice": {
        "yoga": ["Pranayama", "Shavasana", "Legs Up The Wall"],
        "diet": ["Light Food", "Carbohydrates", "Fresh Fruits"],
        "avoid": ["Fried Food", "Spicy Food", "Egg Yolk"]
    },
    "dengue": {
        "yoga": ["Shavasana", "Pranayama", "Light Walking"],
        "diet": ["Papaya Leaf Juice", "Fluids", "Protein Rich Food"],
        "avoid": ["Non-Vegetarian", "Spicy Food", "Oily Food"]
    },
    "malaria": {
        "yoga": ["Shavasana", "Pranayama", "Light Stretching"],
        "diet": ["High Protein", "Fresh Fruits", "Fluids"],
        "avoid": ["Fried Food", "Junk Food", "Alcohol"]
    },
    "pneumonia": {
        "yoga": ["Deep Breathing", "Shavasana", "Pranayama"],
        "diet": ["High Protein", "Vitamin C", "Fluids"],
        "avoid": ["Dairy", "Fried Food", "Cold Drinks"]
    },
    "bronchitis": {
        "yoga": ["Pranayama", "Bhujangasana", "Anulom Vilom"],
        "diet": ["Warm Water", "Ginger", "Garlic"],
        "avoid": ["Dairy", "Dust", "Smoking"]
    },
    "gastroenteritis": {
        "yoga": ["Pavanmuktasana", "Supta Baddha Konasana", "Shavasana"],
        "diet": ["Probiotics", "Oats", "Bananas"],
        "avoid": ["Spicy Food", "Caffeine", "Alcohol"]
    },
    "gerd": {
        "yoga": ["Balasana", "Pavanmuktasana", "Shavasana"],
        "diet": ["Low Fat Food", "Fiber", "Alkaline Food"],
        "avoid": ["Citrus", "Tomato", "Chocolate"]
    },
    "hepatitis a": {
        "yoga": ["Shavasana", "Pranayama", "Light Walking"],
        "diet": ["Protein", "Vitamins", "Low Sodium"],
        "avoid": ["Alcohol", "Fatty Food", "Processed Meat"]
    },
    "hepatitis b": {
        "yoga": ["Shavasana", "Pranayama", "Light Walking"],
        "diet": ["Protein", "Vitamins", "Low Sodium"],
        "avoid": ["Alcohol", "Fatty Food", "Processed Meat"]
    },
    "hepatitis c": {
        "yoga": ["Shavasana", "Pranayama", "Light Walking"],
        "diet": ["Protein", "Vitamins", "Low Sodium"],
        "avoid": ["Alcohol", "Fatty Food", "Processed Meat"]
    },
    "hepatitis d": {
        "yoga": ["Shavasana", "Pranayama", "Light Walking"],
        "diet": ["Protein", "Vitamins", "Low Sodium"],
        "avoid": ["Alcohol", "Fatty Food", "Processed Meat"]
    },
    "hepatitis e": {
        "yoga": ["Shavasana", "Pranayama", "Light Walking"],
        "diet": ["Protein", "Vitamins", "Low Sodium"],
        "avoid": ["Alcohol", "Fatty Food", "Processed Meat"]
    },
    "alcoholic hepatitis": {
        "yoga": ["Shavasana", "Pranayama", "Light Walking"],
        "diet": ["Protein", "Vitamins", "Low Sodium"],
        "avoid": ["Alcohol", "Fatty Food", "Processed Meat"]
    },
    "chronic cholestasis": {
        "yoga": ["Shavasana", "Pranayama", "Light Walking"],
        "diet": ["Protein", "Vitamins", "Low Sodium"],
        "avoid": ["Alcohol", "Fatty Food", "Processed Meat"]
    },
    "dimorphic hemorrhoids(piles)": {
        "yoga": ["Balasana", "Pavanmuktasana", "Shavasana"],
        "diet": ["Fiber", "Water", "Whole Grains"],
        "avoid": ["Spicy Food", "Processed Food", "Constipation"]
    },
    "peptic ulcer disease": {
        "yoga": ["Balasana", "Pavanmuktasana", "Shavasana"],
        "diet": ["Low Acid Food", "Fiber", "Probiotics"],
        "avoid": ["Spicy Food", "Caffeine", "Alcohol"]
    },
    "cervical spondylosis": {
        "yoga": ["Bhujangasana", "Balasana", "Pranayama"],
        "diet": ["Calcium", "Vitamin D", "Anti-inflammatory Food"],
        "avoid": ["Processed Food", "Sugar", "Sedentary Lifestyle"]
    },
    "paralysis (brain haemorrhage)": {
        "yoga": ["Passive Exercises", "Shavasana", "Pranayama"],
        "diet": ["Balanced Diet", "Protein", "Fiber"],
        "avoid": ["Heavy Food", "Sedentary Lifestyle"]
    },
    "paroxysmal positional vertigo": {
        "yoga": ["Brandt-Daroff Exercises", "Shavasana", "Pranayama"],
        "diet": ["Hydration", "Vitamin D", "Balanced Meals"],
        "avoid": ["Salt", "Caffeine", "Alcohol"]
    },
    "psoriasis": {
        "yoga": ["Bhujangasana", "Balasana", "Pranayama"],
        "diet": ["Omega-3 Fatty Acids", "Vitamin D", "Anti-inflammatory Food"],
        "avoid": ["Alcohol", "Processed Food", "Red Meat"]
    },
    "impetigo": {
        "yoga": ["Pranayama", "Shavasana", "Light Walking"],
        "diet": ["Vitamin C", "Protein", "Hydration"],
        "avoid": ["Sugary Food", "Junk Food"]
    },
    "fungal infection": {
        "yoga": ["Pranayama", "Bhujangasana", "Shavasana"],
        "diet": ["Probiotics", "Garlic", "Coconut Oil"],
        "avoid": ["Sugar", "Processed Food", "Dairy"]
    },
    "drug reaction": {
        "yoga": ["Shavasana", "Pranayama", "Balasana"],
        "diet": ["Hydration", "Light Food", "Fiber"],
        "avoid": ["Trigger Foods", "Alcohol", "Spicy Food"]
    },
    "allergy": {
        "yoga": ["Pranayama", "Bhujangasana", "Anulom Vilom"],
        "diet": ["Vitamin C", "Honey", "Anti-inflammatory Food"],
        "avoid": ["Allergens", "Processed Food", "Dairy"]
    },
    "typhoid": {
        "yoga": ["Shavasana", "Pranayama", "Light Walking"],
        "diet": ["High Protein", "Hydration", "Light Meals"],
        "avoid": ["Spicy Food", "Fried Food", "Raw Vegetables"]
    },
    "tuberculosis": {
        "yoga": ["Pranayama", "Bhujangasana", "Shavasana"],
        "diet": ["High Protein", "Vitamin C", "Calories"],
        "avoid": ["Alcohol", "Tobacco", "Processed Food"]
    },
    "varicose veins": {
        "yoga": ["Legs Up The Wall", "Pavanmuktasana", "Shavasana"],
        "diet": ["Fiber", "Vitamin C", "Flavonoids"],
        "avoid": ["Salt", "Processed Food", "Sitting Long Hours"]
    },
    "hypoglycemia": {
        "yoga": ["Pranayama", "Balasana", "Shavasana"],
        "diet": ["Complex Carbs", "Protein", "Small Frequent Meals"],
        "avoid": ["Sugar", "Simple Carbs", "Skipping Meals"]
    },
    "obesity": {
        "yoga": ["Surya Namaskar", "Kapalbhati", "Bhujangasana"],
        "diet": ["Low Calorie Food", "Fiber", "Protein"],
        "avoid": ["Sugar", "Processed Food", "Sedentary Lifestyle"]
    },
    "urinary tract infection": {
        "yoga": ["Pranayama", "Bhujangasana", "Shavasana"],
        "diet": ["Cranberry Juice", "Water", "Probiotics"],
        "avoid": ["Caffeine", "Alcohol", "Spicy Food"]
    },
    "uti": {
        "yoga": ["Pranayama", "Bhujangasana", "Shavasana"],
        "diet": ["Cranberry Juice", "Water", "Probiotics"],
        "avoid": ["Caffeine", "Alcohol", "Spicy Food"]
    },
    "anemia": {
        "yoga": ["Surya Namaskar", "Pranayama", "Virasana"],
        "diet": ["Iron Rich Food", "Vitamin C", "Folate"],
        "avoid": ["Tea", "Coffee", "Calcium Rich Food"]
    },
    "osteoarthritis": {
        "yoga": ["Vrikshasana", "Trikonasana", "Warrior Pose"],
        "diet": ["Calcium", "Vitamin D", "Protein"],
        "avoid": ["Sodium", "Caffeine", "Alcohol"]
    },
    "insomnia": {
        "yoga": ["Shavasana", "Balasana", "Legs Up The Wall"],
        "diet": ["Warm Milk", "Almonds", "Chamomile"],
        "avoid": ["Caffeine", "Sugar", "Screen Time"]
    },
}

# ---------------- PATIENT DASHBOARD ----------------
@login_required
def patient_dashboard(request):
    patient_profile = get_object_or_404(PatientProfile, user=request.user)
    medical_history, _ = MedicalHistory.objects.get_or_create(patient=patient_profile)
    testimonials = Testimonial.objects.all().order_by("-created_at")[:5]
    patient_history,_=PatientHistory.objects.get_or_create(patient=request.user)
    profile_form = PatientProfileForm(instance=patient_profile)
    history_form = PatientHistoryForm(instance=patient_history)
    reports = PatientReport.objects.filter(patient=request.user)  
    report_form = PatientReportForm() 
    testimonial_form = TestimonialForm()
    prescriptions = Prescription.objects.filter(patient=request.user).order_by('-date_issued')[:3]
    prescriptions_full = Prescription.objects.filter(patient=request.user).order_by('-date_issued')
    appointments = Appointment.objects.filter(patient=request.user)
    for appointment in appointments:
        appointment.has_unread_messages = appointment.messages.filter(
            is_read=False, sender=appointment.doctor
        ).exists()

    # Get prediction history and latest prediction for lifestyle recommendations
    prediction_history = PredictionHistory.objects.filter(user=request.user)
    latest_prediction = prediction_history.first() if prediction_history.exists() else None
    
# Get lifestyle recommendations based on predicted disease
    lifestyle_recommendations = None
    if latest_prediction and latest_prediction.predicted_disease:
        raw_disease = latest_prediction.predicted_disease.strip()
        disease_name = raw_disease.lower()
        norm_disease = ml_utils.normalize_disease_name(raw_disease)
        
        # Try multiple variants for robust matching
        possible_keys = [
            disease_name,
            norm_disease,
            norm_disease.replace('_', ' ')
        ]
        
        for key in possible_keys:
            if key in LIFESTYLE_RECOMMENDATIONS:
                lifestyle_recommendations = LIFESTYLE_RECOMMENDATIONS[key]
                break
        
        if not lifestyle_recommendations:
            print(f"No lifestyle recommendations found for '{raw_disease}' (tried: {possible_keys})")

    if request.method == "POST":
        if "update_profile" in request.POST:
            profile_form = PatientProfileForm(request.POST, request.FILES, instance=patient_profile)
            if profile_form.is_valid():
                profile_form.save()
                messages.success(request, "Profile updated successfully!")
                return redirect("patient_dashboard")

        elif "update_history" in request.POST:
            history_form = MedicalHistoryForm(request.POST, instance=medical_history)
            if history_form.is_valid():
                history_form.save()
                messages.success(request, "Medical history updated successfully!")
                return redirect("patient_dashboard")

        elif "upload_report" in request.POST:
            report_form = PatientReportForm(request.POST, request.FILES)
            if report_form.is_valid():
                report = report_form.save(commit=False)
                report.patient = request.user  # FIX: Use request.user (User instance) instead of patient_profile (PatientProfile instance)
                report.save()
                messages.success(request, "Report uploaded successfully!")
                return redirect("patient_dashboard")

        elif "submit_testimonial" in request.POST:
            testimonial_form = TestimonialForm(request.POST)
            if testimonial_form.is_valid():
                testimonial = testimonial_form.save(commit=False)
                testimonial.patient = request.user
                testimonial.save()
                messages.success(request, "Your testimonial has been submitted successfully!")
                return redirect("patient_dashboard")

    return render(
        request,
    "healthcare_app/patient_dashboard.html",
  {
    "patient_profile": patient_profile,
    "patient_history": medical_history,
    "profile_form": profile_form,
    "history_form": history_form,
    "report_form": report_form,
    "testimonial_form": testimonial_form,
    "history": prediction_history,
    "reports": reports,
    "testimonials":testimonials,
    "appointments":appointments,
    "prescriptions":prescriptions,
    "prescriptions_full":prescriptions_full,
    "lifestyle_recommendations": lifestyle_recommendations,
    "latest_prediction": latest_prediction,
}

    )



@login_required
def patient_details(request, patient_id):
    doctor = request.user
    patient = get_object_or_404(User, id=patient_id, user_type="patient")
    print(patient)

    # Ensure the doctor has an appointment with this patient
    if not Appointment.objects.filter(doctor=doctor, patient=patient).exists():
        messages.error(request, "You are not authorized to view this patient's details.")
        return redirect('doctor_dashboard')
    
    # Fetch patient's medical history from MedicalHistory (linked to PatientProfile)
    # This matches where patients save their medical history in patient_dashboard
    
    patient_profile = get_object_or_404(PatientProfile, user=patient)
    patient_history, _ = MedicalHistory.objects.get_or_create(patient=patient_profile)
    
    # Fetch reports and prescriptions
    reports = PatientReport.objects.filter(patient=patient)
    prescriptions = Prescription.objects.filter(patient=patient, doctor=doctor)

    return render(request, "healthcare_app/patient_details.html", {
        "patient": patient,
        "patient_history": patient_history,
        "reports": reports,
        "prescriptions": prescriptions,

    })

# ---------------- DOCTOR DASHBOARD ----------------

@login_required
def doctor_dashboard(request):
    # Doctor verification check
    if request.user.user_type != "doctor" or not request.user.is_doctor_approved:
        messages.warning(request, "Your doctor account is under admin verification.")
        return render(request, "healthcare_app/doctor_verification_pending.html")

    doctor_profile, _ = DoctorProfile.objects.get_or_create(user=request.user)

    profile_form = DoctorProfileForm(instance=doctor_profile)

    if request.method == "POST" and "update_doctor_profile" in request.POST:
        profile_form = DoctorProfileForm(
            request.POST, request.FILES, instance=doctor_profile
        )
        if profile_form.is_valid():
            profile_form.save()
            license_file = request.FILES.get('doctor_license')
            if license_file:
                request.user.doctor_license=license_file
                request.user.save()
            messages.success(request, "Profile updated successfully")
            return redirect("doctor_dashboard")

    # ✅ IMPORTANT FIX: doctor=request.user
    appointments = Appointment.objects.filter(
        doctor=request.user
    ).order_by("date")

    # Patients list
    patients = User.objects.filter(
        user_type="patient",
        patient_appointments__doctor=request.user
    ).distinct()

    # Unread messages flag
    for appointment in appointments:
        appointment.has_unread_messages = (
            appointment.messages
            .filter(is_read=False)
            .exclude(sender=request.user)
            .exists()
        )

    # Confirmed appointments count
    confirmed_appointments = appointments.filter(status="confirmed")
    confirmed_appointments_count = confirmed_appointments.count()

    # ---------------- DATA VISUALIZATION ----------------
    chart_monthly = chart_weekly = chart_status = None

    if appointments.exists():
        df = pd.DataFrame(
            list(appointments.values("date", "status", "patient"))
        )

        if not df.empty:
            df["Month"] = pd.to_datetime(df["date"]).dt.strftime("%b %Y")
            df["Weekday"] = pd.to_datetime(df["date"]).dt.day_name()

            # Monthly trend
            monthly_counts = df.groupby("Month").size().reset_index(name="Count")
            fig_monthly = px.line(
                monthly_counts,
                x="Month",
                y="Count",
                title="📅 Monthly Appointment Trend",
                markers=True,
                line_shape="spline",
            )
            fig_monthly.update_layout(title_x=0.5)

            # Weekly trend
            weekday_counts = df["Weekday"].value_counts().reset_index()
            weekday_counts.columns = ["Weekday", "Count"]
            fig_weekly = px.bar(
                weekday_counts,
                x="Weekday",
                y="Count",
                title="📆 Weekly Bookings",
                text_auto=True,
            )
            fig_weekly.update_layout(title_x=0.5)

            # Status pie
            status_counts = df["status"].value_counts().reset_index()
            status_counts.columns = ["Status", "Count"]
            fig_status = px.pie(
                status_counts,
                names="Status",
                values="Count",
                title="🩺 Appointment Status",
            )
            fig_status.update_layout(title_x=0.5)

            chart_monthly = fig_monthly.to_html(full_html=False)
            chart_weekly = fig_weekly.to_html(full_html=False)
            chart_status = fig_status.to_html(full_html=False)

    return render(
        request,
        "healthcare_app/doctor_dashboard.html",
        {
            "doctor_profile": doctor_profile,
            "profile_form": profile_form,
            "appointments": appointments,
            "confirmed_appointments_count": confirmed_appointments_count,
            "patients": patients,
            "chart_monthly": chart_monthly,
            "chart_weekly": chart_weekly,
            "chart_status": chart_status,
        },
    )

# ---------------- DISEASE PREDICTION ----------------
@login_required
def disease_prediction(request):
    return render(request, "healthcare_app/disease_prediction.html")


#------------testimonial delete---------------
@login_required
def delete_feedback(request,id):
    testimonial = get_object_or_404(Testimonial,id=id)
    if testimonial.patient == request.user:
        testimonial.delete()
    return redirect('home')
 
@login_required
def edit_feedback(request, id):
    testimonial = get_object_or_404(Testimonial, id=id)

    # 🔐 only owner can edit
    if testimonial.patient != request.user:
        return redirect("home")

    if request.method == "POST":
        testimonial.feedback = request.POST.get("feedback")
        testimonial.rating = request.POST.get("rating")
        testimonial.save()
        return redirect("home")

    return redirect("home")






# @login_required
# def disease_prediction(request):
#     prediction_result = None
#     disease_details = None  # Store disease details here

#     if request.method == "POST":
#         form = SymptomForm(request.POST)
#         if form.is_valid():
#             symptoms = form.cleaned_data["symptoms"]

#             try:
#                 response = requests.post(FLASK_API_URL, json={"symptoms": symptoms})

#                 if response.status_code == 200:
#                     prediction_result = response.json()
#                     predicted_disease = prediction_result.get("final_prediction")

#                     # ✅ Get additional disease details
#                     disease_details = get_disease_details(predicted_disease)

#                     # ✅ Save Prediction History
#                     PredictionHistory.objects.create(
#                         user=request.user,
#                         symptoms=symptoms,
#                         predicted_disease=predicted_disease
#                     )

#                 else:
#                     prediction_result = {"error": "Failed to fetch prediction from API"}

#             except requests.exceptions.RequestException as e:
#                 prediction_result = {"error": f"API request failed: {e}"}

#     else:
#         form = SymptomForm()

#     return render(request, "healthcare_app/disease_prediction.html", {
#         "form": form,
#         "prediction": prediction_result,
#         "disease_details": disease_details  # ✅ Pass disease details to template
#     })

# def get_disease_details(predicted_disease):
#     """Retrieve disease description, tests, and medications from CSV"""
#     try:
#         df = pd.read_csv(CSV_FILE_PATH)

#         # Normalize disease names
#         df["Prognosis"] = df["Prognosis"].str.strip().str.lower()
#         predicted_disease = predicted_disease.strip().lower()

#         # Find the disease
#         disease_info = df[df["Prognosis"] == predicted_disease]

#         if not disease_info.empty:
#             return {
#                 "description": disease_info.iloc[0]["Description"],
#                 "tests": disease_info.iloc[0]["Medical Test"],
#                 "medications": disease_info.iloc[0]["Medications"]
#             }
#         else:
#             return {"description": "No details available.", "tests": "N/A", "medications": "N/A"}

#     except FileNotFoundError:
#         return {"description": "CSV file not found.", "tests": "N/A", "medications": "N/A"}
#     except Exception as e:
#         return {"description": f"Error fetching data: {e}", "tests": "N/A", "medications": "N/A"}


@login_required
def disease_prediction(request):
    prediction_result = None

    if request.method == "POST":
        form = SymptomForm(request.POST)

        if form.is_valid():
            symptoms = form.cleaned_data["symptoms"]

            try:
                # CLEAN INPUT (IMPORTANT FIX)
                symptom_list = [s.strip() for s in symptoms.split(",")]

                prediction_result = ml_utils.predict_disease(symptom_list)

                predicted_disease = prediction_result.get("disease", "Unknown")

            except Exception as e:
                prediction_result = {
                    "disease": "Prediction Failed",
                    "description": str(e),
                    "precautions": [],
                    "medicines": []
                }
                predicted_disease = "Prediction Failed"

            PredictionHistory.objects.create(
                user=request.user,
                symptoms=symptoms,
                predicted_disease=predicted_disease
            )

    else:
        form = SymptomForm()

    return render(request, "healthcare_app/disease_prediction.html", {
        "form": form,
        "prediction": prediction_result
    })

def predict_health_condition(age, bmi, blood_pressure, heart_rate, blood_sugar, cholesterol):
    """Load trained model and encoder, predict Health Condition."""
    try:
        if not os.path.exists(MODEL_PATH):
            return "Model not found", f"Model file missing at {MODEL_PATH}"
        if not os.path.exists(ENCODER_PATH):
            return "Encoder not found", f"Encoder file missing at {ENCODER_PATH}"
        
        with open(MODEL_PATH, 'rb') as f:
            model = pickle.load(f)
        with open(ENCODER_PATH, 'rb') as f:
            label_encoder = pickle.load(f)
        
        # Parse blood_pressure to numeric (e.g. "120/80" -> 120)
        bp_numeric = float(blood_pressure.split('/')[0].strip()) if '/' in blood_pressure else float(blood_pressure)
        
        # Prepare feature array
        features = ['Age', 'BMI', 'Blood Pressure', 'Heart Rate', 'Blood Sugar', 'Cholesterol']
        feature_values = [[age, bmi, bp_numeric, heart_rate, blood_sugar, cholesterol]]
        X = pd.DataFrame(feature_values, columns=features)
        
        # Predict encoded class
        encoded_pred = model.predict(X)[0]
        
        # Decode to readable health condition
        health_condition = label_encoder.inverse_transform([encoded_pred])[0]
        
        # Determine specific health risks (use bp_numeric)
        risks = determine_health_risk(bmi, bp_numeric, heart_rate, blood_sugar, cholesterol, health_condition)
        
        return health_condition, risks
        
    except Exception as e:
        return "Prediction Error", f"Model loading failed: {str(e)}"

def determine_health_risk(bmi, bp, heart_rate, blood_sugar, cholesterol, health_status):
    """Determine specific health risks based on thresholds."""
    risks = []
    if bmi >= 30:
        risks.append("Obesity")
    elif 25 <= bmi < 30:
        risks.append("Overweight")
    if bp >= 140:
        risks.append("Hypertension")
    elif 120 <= bp < 140:
        risks.append("Pre-Hypertension")
    if blood_sugar >= 130:
        risks.append("Diabetes")
    elif 100 <= blood_sugar < 130:
        risks.append("Pre-Diabetes")
    if cholesterol >= 250:
        risks.append("Heart Disease")
    elif 200 <= cholesterol < 250:
        risks.append("Elevated Cholesterol")
    if heart_rate >= 100:
        risks.append("Tachycardia")
    elif heart_rate <= 50:
        risks.append("Bradycardia")
    
    if health_status in ["At Risk", "High Risk"] and not risks:
        risks.append("General Health Risk")
    
    return ", ".join(risks) if risks else "No Risk"


@login_required
def health_trends(request):
    predictions = PredictionHistory.objects.filter(prediction_date__gte=timezone.now() - timezone.timedelta(days=30))
    symptom_chart_html = disease_chart_html = heatmap_chart_html = None
    
    if predictions.exists():
        df = pd.DataFrame(list(predictions.values('symptoms', 'predicted_disease')))
        df['symptoms'] = df['symptoms'].str.split(r',\s*')
        all_symptoms = [symptom.strip() for sublist in df['symptoms'] for symptom in sublist if symptom]
        symptom_counts = pd.Series(all_symptoms).value_counts().reset_index()
        symptom_counts.columns = ['Symptom', 'Count']

        fig_symptoms = px.bar(
            symptom_counts.head(10), x='Symptom', y='Count', title="Top 10 Symptoms This Month",
            text_auto=True, color_discrete_sequence=['#007BFF']
        )
        fig_symptoms.update_layout(
            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=50, r=50, t=50, b=100),
            title_x=0.5, font=dict(size=14)
        )
        symptom_chart_html = fig_symptoms.to_html(full_html=False)

        disease_counts = df['predicted_disease'].value_counts().reset_index()
        disease_counts.columns = ['Disease', 'Count']
        fig_diseases = px.bar(
            disease_counts.head(10), y='Disease', x='Count', title="Top 10 Diagnosed Diseases",
            text_auto=True, orientation='h', color_discrete_sequence=['#FF5733']
        )
        fig_diseases.update_layout(
            margin=dict(l=150, r=50, t=50, b=50), title_x=0.5, font=dict(size=14)
        )
        disease_chart_html = fig_diseases.to_html(full_html=False)

        heatmap_df = df.explode('symptoms').dropna(subset=['symptoms', 'predicted_disease'])
        heatmap_df['symptoms'] = heatmap_df['symptoms'].str.strip()
        heatmap_df = heatmap_df.dropna(subset=['symptoms', 'predicted_disease'])
        symptom_matrix = heatmap_df.pivot_table(values=None, index='symptoms', columns='predicted_disease', aggfunc='size', fill_value=0)
        fig_heatmap = go.Figure(
            data=go.Heatmap(
                z=symptom_matrix.values, x=symptom_matrix.columns, y=symptom_matrix.index,
                colorscale='Viridis', hoverongaps=False
            )
        )
        fig_heatmap.update_layout(
            title="Symptom Co-Occurrence Heatmap", xaxis_title="Diseases", yaxis_title="Symptoms",
            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
            title_x=0.5, font=dict(size=14)
        )
        heatmap_chart_html = fig_heatmap.to_html(full_html=False)
    
    return render(request, 'healthcare_app/health_trends.html', {
        'symptom_chart': symptom_chart_html,
        'disease_chart': disease_chart_html,
        'heatmap_chart': heatmap_chart_html,
    })




@login_required
def health_history(request):
    history = HealthPredictionHistory.objects.filter(
        user=request.user).order_by("-created_at")
    charts = {}

    if history.exists():
        for key in ["bmi", "blood_pressure", "heart_rate", "blood_sugar", "cholesterol"]:
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.plot(history.values_list("created_at", flat=True), 
                    history.values_list(key, flat=True), 
                    marker="o", linestyle="-", label=key.replace("_", " ").title())
            ax.legend()
            ax.set_title(f"{key.replace('_', ' ').title()} Trend")
            ax.set_xlabel("Date")
            ax.set_ylabel("Value")
            ax.grid()

            buffer = BytesIO()
            plt.savefig(buffer, format="png")
            buffer.seek(0)
            charts[key.replace("_", " ").title()] = base64.b64encode(buffer.getvalue()).decode("utf-8")
            buffer.close()
            plt.close(fig)

    return render(request, "healthcare_app/health_history.html", {"history": history, "charts": charts})


@login_required
def health_history(request):
    history = HealthPredictionHistory.objects.filter(user=request.user).order_by("-created_at")
    charts = {}

    if history.exists():
        for key in ["bmi", "blood_pressure", "heart_rate", "blood_sugar", "cholesterol"]:
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.plot(history.values_list("created_at", flat=True),
                    history.values_list(key, flat=True),
                    marker="o", linestyle="-", label=key.replace("_", " ").title())
            ax.legend()
            ax.set_title(f"{key.replace('_', ' ').title()} Trend")
            ax.set_xlabel("Date")
            ax.set_ylabel("Value")
            ax.grid()

            buffer = BytesIO()
            plt.savefig(buffer, format="png")
            buffer.seek(0)
            charts[key.replace("_", " ").title()] = base64.b64encode(buffer.getvalue()).decode("utf-8")
            buffer.close()
            plt.close(fig)

    return render(request, "healthcare_app/health_history.html", {"history": history, "charts": charts})

@login_required
def health_prediction(request):
    prediction_result = None

    if request.method == "POST":
        form = HealthPredictionForm(request.POST)
        if form.is_valid():
            age = form.cleaned_data["age"]
            bmi = form.cleaned_data["bmi"]
            blood_pressure = form.cleaned_data["blood_pressure"]
            heart_rate = form.cleaned_data["heart_rate"]
            blood_sugar = form.cleaned_data["blood_sugar"]
            cholesterol = form.cleaned_data["cholesterol"]

            predicted_condition, health_risk = predict_health_condition(
                age, bmi, blood_pressure, heart_rate, blood_sugar, cholesterol
            )

            prediction_result = {
                "predicted_health_condition": predicted_condition,
                "health_risk": health_risk
            }

            # Save to history
            HealthPredictionHistory.objects.create(
                user=request.user,
                age=age,
                bmi=bmi,
                blood_pressure=blood_pressure,
                heart_rate=heart_rate,
                blood_sugar=blood_sugar,
                cholesterol=cholesterol,
                predicted_health_condition=predicted_condition,
                health_risk=health_risk
            )

    else:
        form = HealthPredictionForm()
    
    return render(request, "healthcare_app/health_prediction.html", {
        "form": form,
        "prediction": prediction_result
    })

@login_required
def prediction_history(request):
    history = PredictionHistory.objects.filter(user=request.user).order_by("-prediction_date")
    return render(request, "healthcare_app/prediction_history.html", {"history": history})



#-----------APPOINTMENT------------
@login_required
def book_appointment(request):
    if request.method == "POST":
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.patient = request.user
            appointment.status= 'pending'
            appointment.save()
            return redirect('appointment_list')
        
    else:
        form = AppointmentForm()
    doctors = User.objects.filter(user_type='doctor')

    return render(request,"healthcare_app/book_appointment.html",{
        "form":form,
        "doctors":doctors
        })

@login_required
def appointment_list(request):
    if request.user.user_type == 'doctor':
        appointments = Appointment.objects.filter(doctor=request.user)
    else:
        appointments = Appointment.objects.filter(patient=request.user)
    return render(request,"healthcare_app/appointment_list.html",{"appointments":appointments})


@login_required
def cancel_appointment(request,appointment_id):
    appointment = get_object_or_404(Appointment,id=appointment_id)

    if request.user == appointment.patient:
        appointment.status = 'cancelled'
        appointment.save()
    else:
        messages.error(request,"You can only cancel your own appointments.")
    return redirect('appointment_list')


@login_required
def approve_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id, doctor=request.user)
    appointment.status = 'confirmed'
    appointment.save()
    messages.success(request, "Appointment Approved!")
    return redirect('doctor_dashboard')


@login_required
def reject_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id, doctor=request.user)
    appointment.status = 'cancelled'
    appointment.save()
    messages.warning(request, "Appointment Rejected!")
    return redirect('doctor_dashboard')


@login_required
def issue_prescription(request):
    if request.user.user_type != 'doctor':
        return redirect('dashboard')

    if request.method == "POST":
        form = PrescriptionForm(request.POST)
        if form.is_valid():
            prescription = form.save(commit=False)
            prescription.doctor = request.user
            prescription.save()
            messages.success(request, "Prescription issued successfully!")
            return redirect('prescription_list')
    else:
        form = PrescriptionForm()
    
    return render(request, 'healthcare_app/issue_prescription.html', {'form': form})

# ✅ View Prescriptions (For Patients)
@login_required
def prescription_list(request):
    if request.user.user_type == 'doctor':
        prescriptions = Prescription.objects.filter(doctor=request.user)
    else:
        prescriptions = Prescription.objects.filter(patient=request.user)

    return render(request, 'healthcare_app/prescription_list.html', {'prescriptions': prescriptions})



@login_required
def message_thread(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)

    # Check user access
    if request.user != appointment.patient and request.user != appointment.doctor:
        return redirect('home')

    # Mark unread messages as read
    appointment.messages.filter(is_read=False).exclude(sender=request.user).update(is_read=True)

    # Get all messages
    messages = appointment.messages.order_by('timestamp')

    # Handle message submission (including image)
    if request.method == 'POST':
        form = MessageForm(request.POST, request.FILES)
        if form.is_valid():
            message = form.save(commit=False)
            message.appointment = appointment
            message.sender = request.user
            message.save()
            return redirect('message_thread', appointment_id=appointment.id)
    else:
        form = MessageForm()

    return render(request, 'healthcare_app/message_thread.html', {
        'appointment': appointment,
        'messages': messages,
        'form': form
    })

@login_required
def send_message_ajax(request, appointment_id):
    if request.method == "POST":
        appointment = get_object_or_404(Appointment, id=appointment_id)

        # Check user access
        if request.user != appointment.patient and request.user != appointment.doctor:
            return JsonResponse({'error': 'Unauthorized'}, status=403)

        form = MessageForm(request.POST, request.FILES)
        if form.is_valid():
            message = form.save(commit=False)
            message.appointment = appointment
            message.sender = request.user
            message.save()

            html = render_to_string('healthcare_app/partials/message.html', {
                'message': message,
                'user': request.user
            })

            return JsonResponse({'message_html': html})

    return JsonResponse({'error': 'Invalid request'}, status=400)

@csrf_exempt
def delete_message(request, pk):
    if request.method == 'POST':
        try:
            message = Message.objects.get(pk=pk, sender=request.user)
            message.delete()
            return JsonResponse({'success': True})
        except Message.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Message not found or permission denied'})

@csrf_exempt
def edit_message(request, pk):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            content = data.get('content', '').strip()

            message = Message.objects.get(pk=pk, sender=request.user)
            message.content = content
            message.save()
            return JsonResponse({'success': True})
        except Message.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Message not found or permission denied'})


@login_required
def admin_dashboard(request):
    if not (request.user.is_superuser or request.user.user_type == 'admin'):
        messages.error(request, 'Admin access required.')
        return redirect('home')

    pending_doctors = User.objects.filter(user_type='doctor', is_doctor_approved=False).order_by('-date_joined')
    
    total_users = User.objects.count()
    total_doctors = User.objects.filter(user_type='doctor').count()
    total_patients = User.objects.filter(user_type='patient').count()

    all_users = User.objects.all().order_by('-date_joined')[:20]
    verified_doctors = User.objects.filter(user_type='doctor', is_doctor_approved=True).order_by('-date_joined')[:20]
    all_patients = User.objects.filter(user_type='patient').order_by('-date_joined')[:20]

    context = {
        'pending_doctors': pending_doctors,
        'pending_count': pending_doctors.count(),
        'total_users': total_users,
        'total_doctors': total_doctors,
        'total_patients': total_patients,
        'all_users': all_users,
        'verified_doctors': verified_doctors,
        'all_patients': all_patients,
    }
    return render(request, 'healthcare_app/admin_dashboard.html', context)

@login_required
def approve_doctor(request, doctor_id):
    if not request.user.is_superuser:
        messages.error(request, 'Admin access required.')
        return redirect('home')

    doctor = get_object_or_404(User, id=doctor_id, user_type='doctor', is_doctor_approved=False)
    doctor.is_doctor_approved = True
    doctor.save()
    DoctorProfile.objects.get_or_create(user=doctor)
    messages.success(request, f'Doctor {doctor.username} approved successfully!')
    return redirect('admin_dashboard')

@login_required
def reject_doctor(request, doctor_id):
    if not request.user.is_superuser:
        messages.error(request, 'Admin access required.')
        return redirect('home')

    doctor = get_object_or_404(User, id=doctor_id, user_type='doctor')
    messages.warning(request, f'Registration for Doctor {doctor.username} rejected.')
    return redirect('admin_dashboard')


from django.shortcuts import render
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings

from groq import Groq
import json


# 👉 Chat page render
@login_required
def chat_view(request):
    from .models import ChatPermission
    permission, _ = ChatPermission.objects.get_or_create(user=request.user)
    return render(request, 'healthcare_app/chat.html', {
        'can_access_health_records': permission.can_access_health_records
    })


@csrf_exempt
@login_required
def toggle_chat_permission(request):
    from .forms import ChatPermissionForm
    from .models import ChatPermission
    form = ChatPermissionForm(user=request.user)
    form.save(user=request.user)
    permission = ChatPermission.objects.get(user=request.user)
    return JsonResponse({
        'success': True,
        'can_access': permission.can_access_health_records,
        'message': 'Health records access ' + ('granted' if permission.can_access_health_records else 'revoked')
    })


# 👉 Chat API
@csrf_exempt
@login_required
def chat_api(request):

    if request.method != 'POST':
        return JsonResponse({'error': 'Only POST allowed'}, status=405)

    try:
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()

        if not user_message:
            return JsonResponse({'error': 'Message required'}, status=400)

    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    # 👉 Optional: emergency check
    if "emergency" in user_message.lower():
        return JsonResponse({
            "reply": "⚠️ This seems serious. Please contact a doctor immediately."
        })

    # 👉 Get upcoming appointments
    from .models import Appointment

    appts = Appointment.objects.filter(
        patient=request.user
    ).order_by('date')[:3]

    appt_text = '\n'.join([
        f"• {a.date.strftime('%Y-%m-%d')} {a.time} - Dr. {a.doctor.username} ({a.reason[:30]}...)"
        for a in appts
    ]) or "No upcoming appointments."

    # 👉 System prompt
    system_prompt = f"""
You are a friendly healthcare chatbot assistant.

Patient's upcoming appointments:
{appt_text}

You can help with:
- General health questions
- Medicine information
- Appointment details

Rules:
1. Keep answers simple and clear
2. Mention side effects if needed
3. Do not give strict medical diagnosis
4. Always end with: "This is general information. Consult your doctor."

Be polite and conversational.
"""

    try:
        if not settings.GROQ_API_KEY:
            raise ValueError("API key not found")

        client = Groq(api_key=settings.GROQ_API_KEY)

        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            temperature=0.7,
            max_tokens=500
        )

        ai_reply = response.choices[0].message.content.strip()

    except Exception as e:
        ai_reply = (
            "⚠️ Chatbot error. Please try again later.\n"
            "Make sure your API key is correct."
        )

    return JsonResponse({'reply': ai_reply})