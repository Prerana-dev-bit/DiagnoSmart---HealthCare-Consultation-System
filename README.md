# 🏥 DiagnoSmart – Digital HealthCare Assistant

> A full-stack AI-powered healthcare web application built with Python, Django, React.js, and Machine Learning — enabling smart disease prediction, doctor-patient interaction, medicine ordering, and real-time AI chatbot support.

---

## 📌 Table of Contents

- [About the Project](#about-the-project)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [ML Models Used](#ml-models-used)
- [Screenshots](#screenshots)
- [Author](#author)

---

## 📖 About the Project

**DiagnoSmart** is a Digital HealthCare Assistant that bridges the gap between patients and doctors through technology. It provides automated disease prediction using machine learning, real-time doctor-patient communication, appointment management, medicine ordering, prescription management, and an AI-powered patient chatbot — all in one platform.

Built following complete **SDLC phases** — from requirement gathering and system design to development, testing, and deployment.

---

## ✨ Features

### 👤 Patient Portal
- Register and log in securely
- **Disease Prediction** — Enter symptoms and get ML-based disease predictions
- **Health Risk Prediction** — Predict health risks based on vitals and history
- **Health Trends** — View graphical trends of your health data over time
- **Prediction History** — Access past disease and health prediction records
- **Book Appointments** — Schedule appointments with available doctors
- **Medicine Ordering** — Browse, add to cart, and order medicines
- **View Prescriptions** — Access prescriptions issued by doctors
- **AI Patient Chatbot** — Real-time health query resolution powered by Groq API
- **Messaging** — Communicate directly with doctors via message threads
- **Patient Reports** — Upload and view medical reports

### 🩺 Doctor Portal
- Secure doctor registration with license verification
- **Doctor Dashboard** — View assigned patients and appointments
- **Issue Prescriptions** — Create and manage patient prescriptions
- **Patient Details** — View complete patient history and reports
- **Appointment Management** — Accept, view, and cancel appointments
- **Health Predictions Access** — View patients' disease prediction history
- **Doctor-Patient Chat** — Communicate with patients directly

### 🔧 Admin Portal
- Admin dashboard for platform management
- Doctor verification and approval
- User and data management

---

## 🛠️ Tech Stack

| Category | Technology |
|---|---|
| **Backend** | Python, Django, Django REST Framework |
| **Frontend** | HTML5, CSS3, JavaScript, Bootstrap 5 |
| **Database** | SQLite, Django ORM |
| **Machine Learning** | Scikit-learn (Random Forest, Naive Bayes, SVM) |
| **AI Chatbot** | Groq API |
| **Version Control** | Git, GitHub |
| **IDE** | VS Code |
| **Methodology** | Agile, SDLC, MVC/MVT |

---

## 📁 Project Structure

```
DiagnoSmart/
│
├── healthcare_project/          # Django project settings
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
│
├── healthcare_app/              # Main Django app
│   ├── models.py                # Database models
│   ├── views.py                 # Core views
│   ├── views_medicine.py        # Medicine & order views
│   ├── urls.py                  # URL routing
│   ├── forms.py                 # Django forms
│   ├── ml_utils.py              # ML model integration
│   ├── admin.py                 # Admin configuration
│   │
│   ├── templates/               # HTML templates
│   │   └── healthcare_app/
│   │       ├── home.html
│   │       ├── patient_dashboard.html
│   │       ├── doctor_dashboard.html
│   │       ├── disease_prediction.html
│   │       ├── health_prediction.html
│   │       ├── health_trends.html
│   │       ├── book_appointment.html
│   │       ├── medicine_list.html
│   │       ├── cart.html
│   │       ├── chat.html
│   │       └── ...
│   │
│   ├── static/                  # CSS, JS, Images
│   │   ├── css/style.css
│   │   └── js/script.js
│   │
│   ├── health_risk_model/       # Health risk ML model
│   │   ├── train_model.py
│   │   └── synthetic_health_data.csv
│   │
│   └── migrations/              # Database migrations (23 migrations)
│
├── ml_model/                    # Disease prediction ML models
│   ├── train_model.py
│   ├── test.py
│   └── generate_extensions.py
│
├── manage.py
├── requirements.txt
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- pip
- virtualenv

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/Prerana-dev-bit/DiagnoSmart---HealthCare-Consultation-System.git
cd DiagnoSmart---HealthCare-Consultation-System

# 2. Create and activate virtual environment
python -m venv env

# Windows
env\Scripts\activate

# Mac/Linux
source env/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Apply database migrations
python manage.py migrate

# 5. Create superuser (admin)
python manage.py createsuperuser

# 6. Train ML models (if not already trained)
python ml_model/train_model.py

# 7. Run the development server
python manage.py runserver
```

### Access the App
```
http://127.0.0.1:8000/
```

---

## 🤖 ML Models Used

| Model | Purpose | Algorithm |
|---|---|---|
| Disease Prediction | Predict disease from symptoms | Random Forest, Naive Bayes, SVM |
| Health Risk Prediction | Predict health risk from vitals | Random Forest |

- **Library:** Scikit-learn
- **Training Data:** Synthetic health dataset (`synthetic_health_data.csv`)
- All models are trained locally and integrated via `ml_utils.py`

---

## 🗄️ Database Models

The application includes the following key models:

- `User` — Custom user model with Doctor/Patient/Admin roles
- `PatientProfile` — Patient personal and health details
- `PatientHistory` — Medical history records
- `HealthPredictionHistory` — ML prediction records
- `Appointment` — Doctor-patient appointments
- `Prescription` — Doctor-issued prescriptions
- `Medicine` — Medicine catalog
- `Order` / `OrderItem` / `Cart` — Medicine ordering system
- `ChatMessage` / `ChatPermission` — Doctor-patient messaging
- `PatientReport` — Medical report uploads
- `Message` — Internal messaging system

---

## 👩‍💻 Author

**Prerana Patil**
- 🎓 MCA Student — Sanjay Ghodawat University, Kolhapur
- 💼 Software Development Intern — ASDR Infotech, Pune
- 🔗 [LinkedIn](https://linkedin.com/in/prerana-patil-745710258)
- 🐙 [GitHub](https://github.com/Prerana-dev-bit)
- 📧 preranapatil3045@gmail.com

---

## 📄 License

This project is developed for academic and portfolio purposes.

---

> ⭐ If you found this project helpful, please give it a star on GitHub!