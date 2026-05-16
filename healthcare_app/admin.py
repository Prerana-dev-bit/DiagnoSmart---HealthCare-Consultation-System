from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.html import mark_safe
from .models import *

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'user_type', 'is_doctor_approved', 'doctor_license_link']
    list_filter = ['user_type', 'is_doctor_approved', 'is_staff', 'is_superuser']
    search_fields = ['username', 'email']
    readonly_fields = ['doctor_license']
    
    fieldsets = UserAdmin.fieldsets + (
        ('Doctor Verification', {
            'fields': ('user_type', 'is_doctor_approved', 'doctor_license')
        }),
    )
    
    def doctor_license_link(self, obj):
        if obj.doctor_license:
            url = obj.doctor_license.url
            return format_html('<a href="{}" target="_blank">View License</a>', url)
        return "No License"
    doctor_license_link.short_description = 'License'
    
    actions = ['approve_doctors']
    
    def approve_doctors(self, request, queryset):
        updated = queryset.update(is_doctor_approved=True)
        self.message_user(request, f'{updated} doctor(s) approved successfully!')
    approve_doctors.short_description = "Approve selected doctors"

# Register other models (remove User from generic register)
admin.site.register(DoctorProfile)
admin.site.register(PatientProfile)
admin.site.register(PredictionHistory)
admin.site.register(Appointment)
admin.site.register(Prescription)
admin.site.register(PatientReport)
admin.site.register(PatientHistory)
admin.site.register(HealthPredictionHistory)
admin.site.register(Cart)
admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(Medicine)
