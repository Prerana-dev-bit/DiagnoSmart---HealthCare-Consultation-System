from django.shortcuts import render
from django.urls import path

from .views_medicine import medicine_list, import_medicines_from_csv, add_to_cart, cart_view, update_cart, remove_from_cart, checkout, order_list
from .views import  appointment_list, approve_appointment, book_appointment, cancel_appointment, dashboard, delete_message, edit_message, health_prediction, health_trends, home, issue_prescription, message_thread, patient_details, prediction_history, prescription_list, register, reject_appointment, send_message_ajax, user_login, user_logout,patient_dashboard,doctor_dashboard,disease_prediction,health_history
from healthcare_app import views

urlpatterns = [
    # Admin routes
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/approve/<int:doctor_id>/', views.approve_doctor, name='approve_doctor'),
    path('admin/reject/<int:doctor_id>/', views.reject_doctor, name='reject_doctor'),
    path('admin/pending-doctors/', views.admin_dashboard, name='admin_pending_doctors'),
    path('',home,name='home'),
    
    #authentication 
    path('auth/register/',register, name='register'),
    path('auth/login/',user_login,name='login'),
    path('auth/logout/', user_logout, name='logout'),
    path('doctor-verification-pending/', lambda r: render(r, "healthcare_app/doctor_verification_pending.html"), name='doctor_verification_pending'),


    #Dashboard Routes
    path('dashboard/', dashboard, name='dashboard'),
    path('patient/dashboard/', patient_dashboard, name='patient_dashboard'),
    path('doctor/dashboard/', doctor_dashboard, name='doctor_dashboard'),
    path("patient/<int:patient_id>/", patient_details, name="patient_details"),


    #Disease Prediction
    path('predict/', disease_prediction, name='disease_prediction'),
    path('history/',prediction_history,name="prediction_history"),

    #feedback
    path("feedback/edit/<int:id>/", views.edit_feedback, name="edit_feedback"),
    path("feedback/delete/<int:id>/", views.delete_feedback, name="delete_feedback"),

    #health-trends
    path('health-trends/', health_trends , name='health_trends'),

    #health prediction
    path("health-history/", health_history, name="health_history"),
    path("health-prediction/", health_prediction, name="health_prediction"),

    #appointments
    path('appointments/book/', book_appointment, name='book_appointment'),
    path('appointments/', appointment_list, name='appointment_list'),
    path('appointments/cancel/<int:appointment_id>/', cancel_appointment, name='cancel_appointment'),

    # Doctor Actions
    path('appointments/approve/<int:appointment_id>/', approve_appointment, name='approve_appointment'),
    path('appointments/reject/<int:appointment_id>/', reject_appointment, name='reject_appointment'),

    #prescriptions
    path('prescriptions/',prescription_list,name='prescription_list'),
    path('prescriptions/issue/', issue_prescription, name='issue_prescription'),


    #chat
    path('appointments/<int:appointment_id>/messages/', message_thread, name='message_thread'),
    path('appointment/<int:appointment_id>/send/', send_message_ajax, name='send_message_ajax'),
    path('delete-message/<int:pk>/', delete_message, name='delete_message'),
    path('edit-message/<int:pk>/', edit_message, name='edit_message'),
path('chat/', views.chat_view, name='chat'),
    path('chat-api/', views.chat_api, name='chat_api'),
    path('chat-permission/', views.toggle_chat_permission, name='toggle_chat_permission'),


    # Medicine URLs
    path('medicines/', medicine_list, name='medicine_list'),
    path('medicines/import/', import_medicines_from_csv, name='import_medicines'),
    path('medicines/add-to-cart/<int:medicine_id>/', add_to_cart, name='add_to_cart'),
    
    # Cart URLs
    path('cart/', cart_view, name='cart'),
    path('cart/update/<int:cart_item_id>/', update_cart, name='update_cart'),
    path('cart/remove/<int:cart_item_id>/', remove_from_cart, name='remove_from_cart'),
    path('checkout/', checkout, name='checkout'),
    path('orders/', order_list, name='order_list'),
]


