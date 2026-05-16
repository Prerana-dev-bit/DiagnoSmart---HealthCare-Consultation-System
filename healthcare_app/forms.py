from datetime import timezone

from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Appointment, ChatPermission, PatientHistory, PatientReport, Prescription, User,DoctorProfile,PatientProfile,MedicalHistory,Testimonial,Message

class UserRegisterForm(UserCreationForm):
    user_type = forms.ChoiceField(choices=User.USER_TYPE_CHOICES)
    doctor_license = forms.FileField(
        required=False, 
        label="Doctor License (PDF/JPG/PNG, max 5MB)",
        help_text="Required for doctors only"
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2', 'user_type', 'doctor_license']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'user_type' in self.data:
            if self.data['user_type'] == 'doctor':
                self.fields['doctor_license'].required = True
            else:
                self.fields['doctor_license'].required = False
    
    def clean(self):
        cleaned_data = super().clean()
        user_type = cleaned_data.get('user_type')
        doctor_license = cleaned_data.get('doctor_license')
        
        if user_type == 'doctor' and not doctor_license:
            raise forms.ValidationError("Doctor license is required for doctor registration.")
        
        if doctor_license:
            file_size = doctor_license.size
            if file_size > 5 * 1024 * 1024:  # 5MB
                raise forms.ValidationError("File size must be less than 5MB.")
        
        return cleaned_data
class DoctorProfileForm(forms.ModelForm):
    profile_image = forms.ImageField(required=False)
    doctor_license = forms.ImageField(required=False)
    label="upload License (PDF/JPG/PNG)",
    help_text="Upload your medical license"
    class Meta:
        model = DoctorProfile
        fields = ['specialization', 'experience', 'contact_number', 'profile_image']
        widgets = {
            'specialization':forms.TextInput(attrs={'class':'form-control'}),
            'experience':forms.TextInput(attrs={'class':'form-control'}),
            'contact_number':forms.TextInput(attrs={'class':'form-control'}),
        }

class PatientProfileForm(forms.ModelForm):
    class Meta:
        model = PatientProfile
        fields = ['age','gender','contact_number','address','profile_image']
        widgets = {
            'age':forms.NumberInput(attrs={'class':'form-control'}),
            'gender':forms.Select(attrs={'class':'form-control'}),
            'contact_number':forms.TextInput(attrs={'class':'form-control'}),
            'address':forms.Textarea(attrs={'class':'form-control','rows':2})
        }

class MedicalHistoryForm(forms.ModelForm):
    class Meta:
        model = MedicalHistory
        fields = ['medical_conditions','allergies','medications','surgeries']
        widgets = {
            'medical_conditions':forms.Textarea(attrs={'class':'form-control','rows':2}),
            'allergies':forms.Textarea(attrs={'class':'form-control','rows':2}),
            'medications':forms.Textarea(attrs={'class':'form-control','rows':2}),
            'surgeries':forms.Textarea(attrs={'class':'form-control','rows':2}),
        }


# raitings
class TestimonialForm(forms.ModelForm):
    class Meta:
        model = Testimonial
        fields = ['feedback', 'rating']
        widgets = {
            'feedback': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Share your experience...'}),
            'rating': forms.Select(attrs={'class': 'form-control'}, choices=[(i, f"{i} Stars") for i in range(1, 6)])
        }


class DoctorProfileForm(forms.ModelForm):
    profile_image = forms.ImageField(required=False)

    class Meta:
        model = DoctorProfile
        fields = ['specialization', 'experience', 'contact_number', 'profile_image']
        widgets = {
            'specialization': forms.TextInput(attrs={'class': 'form-control'}),
            'experience': forms.NumberInput(attrs={'class': 'form-control'}),
            'contact_number': forms.TextInput(attrs={'class': 'form-control'}),
        }

# class SymptomForm(forms.Form):
#     symptoms = forms.CharField(
#         label="Enter Symptoms(comma-separated)",
#         widget=forms.TextInput(attrs={"class":"form-control","placeholder":"e.g., fever, cough, headache"})
#     )

class HealthPredictionForm(forms.Form):
    age = forms.IntegerField(min_value=18, max_value=100, label="Age")
    bmi = forms.FloatField(min_value=10.0, max_value=50.0, label="BMI")
    blood_pressure = forms.CharField(label="Blood Pressure", widget=forms.TextInput(attrs={"placeholder": "e.g., 120/80"}))
    heart_rate = forms.IntegerField(min_value=40, max_value=150, label="Heart Rate")
    blood_sugar = forms.IntegerField(min_value=50, max_value=51200, label="Blood Sugar")
    cholesterol = forms.IntegerField(min_value=100, max_value=400, label="Cholesterol")


# symptom forms
class SymptomForm(forms.Form):
    symptoms = forms.CharField(
        label="Enter Symptoms (comma-separated)",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g., fever, cough, headache"})
    )

#appointment

class AppointmentForm(forms.ModelForm):
    doctor = forms.ModelChoiceField(queryset=User.objects.filter(user_type="doctor"),empty_label="Select a Doctor")
    class Meta:
        model = Appointment
        fields = ['doctor','date','time','reason']
        widgets = {
            'date':forms.DateInput(attrs={'type':'date','class':'form-control'}),
            'time':forms.TimeInput(attrs={'type':'time','class':'form-control'}),
            'reason':forms.Textarea(attrs={'class':'form-control','rows':3}),
        }

class PatientHistoryForm(forms.ModelForm):
    class Meta:
        model = PatientHistory
        fields = ["medical_conditions", "allergies", "medications", "surgeries"]
        widgets = {
            "medical_conditions": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Enter past medical conditions"}),
            "allergies": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Enter any allergies"}),
            "medications": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Enter ongoing medications"}),
            "surgeries": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Enter past surgeries (if any)"}),
        }


# Reports
class PatientReportForm(forms.ModelForm):
    class Meta:
        model = PatientReport
        fields = ["report_name", "report_pdf"]


#prescription
class PrescriptionForm(forms.ModelForm):
    class Meta:
        model = Prescription
        fields = ['patient','diagnosis','prescribed_medicines','additional_notes']
        widgets = {
            'prescribed_medicines':forms.Textarea(attrs={'rows':3}),
            'additional_notes':forms.Textarea(attrs={'rows':3}),
        }
        help_texts ={
            'patient':'Select the patient for this prescription',
            'diagnosis':'Enter the patient’s diagnosis',
            'prescribed_medicines':'List the medicines and dosage instructions.',
            'additional_notes':'Add any additional notes or instructions.',
        }


# chat
class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['content','image']
        widgets = {
            'content':forms.Textarea(attrs={
                'rows':2,
                'placeholder':'Type your message...',
                'id':'chat-input'
            })
        }


class ChatPermissionForm(forms.ModelForm):
    class Meta:
        model = ChatPermission
        fields = []
    
    def save(self, user, commit=True):
        permission, created = ChatPermission.objects.get_or_create(user=user)
        permission.can_access_health_records = not permission.can_access_health_records
        if commit:
            if permission.can_access_health_records and permission.granted_at is None:
                permission.granted_at = timezone.now()
            permission.save()
        return permission


