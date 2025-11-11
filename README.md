# MedLink - Medical Appointment System

A full-stack medical appointment booking system built with React and Django.

## Features

### User Roles
- **Admin**: Manage users, doctors, specialties, and view system statistics
- **Doctor**: Manage availability, view and handle appointments
- **Patient**: Browse doctors, book appointments, view appointment history

### Core Functionality
- ✅ User Registration & Authentication (JWT)
- ✅ Role-based Access Control
- ✅ Doctor Approval System (Admin)
- ✅ Doctor Availability Management
- ✅ Appointment Booking System
- ✅ Real-time Slot Availability
- ✅ Appointment Status Management
- ✅ Search & Filter Doctors
- ✅ Specialty Management

## Tech Stack

### Backend
- Django 5.2.8
- Django REST Framework
- Django REST Framework SimpleJWT
- Django CORS Headers
- SQLite Database

### Frontend
- React 19.2.0
- Redux Toolkit (State Management)
- React Router DOM
- Axios
- Tailwind CSS
- Lucide React (Icons)
- React Toastify (Notifications)

## Installation & Setup

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend/med_link
```

2. Install dependencies:
```bash
pip install djangorestframework djangorestframework-simplejwt django-cors-headers pillow
```

3. Run migrations:
```bash
python manage.py migrate
```

4. Create initial data (admin user & specialties):
```bash
python manage.py init_data
```

5. Start the Django server:
```bash
python manage.py runserver
```

Backend will run on: `http://localhost:8000`

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend/med-link
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

Frontend will run on: `http://localhost:5173`

## Default Credentials

### Admin Account
- Username: `admin`
- Password: `admin123`

## API Endpoints

### Authentication
- POST `/api/auth/register/` - Register new user
- POST `/api/auth/login/` - Login user
- POST `/api/auth/token/refresh/` - Refresh JWT token
- GET `/api/auth/profile/` - Get user profile
- PUT `/api/auth/profile/update/` - Update profile

### Doctors
- GET `/api/doctors/` - List all doctors
- GET `/api/doctors/{id}/` - Get doctor details
- GET `/api/doctors/{id}/available_slots/?date=YYYY-MM-DD` - Get available slots
- PUT `/api/doctors/{id}/` - Update doctor profile

### Appointments
- GET `/api/appointments/` - List appointments
- POST `/api/appointments/` - Create appointment
- POST `/api/appointments/{id}/confirm/` - Confirm appointment (Doctor)
- POST `/api/appointments/{id}/reject/` - Reject appointment (Doctor)
- POST `/api/appointments/{id}/cancel/` - Cancel appointment
- POST `/api/appointments/{id}/complete/` - Complete appointment (Doctor)

### Specialties
- GET `/api/specialties/` - List all specialties
- POST `/api/specialties/` - Create specialty (Admin)

### Users (Admin Only)
- GET `/api/users/` - List all users
- GET `/api/users/pending_doctors/` - List pending doctors
- POST `/api/users/{id}/approve/` - Approve user
- POST `/api/users/{id}/block/` - Block user

### Dashboard (Admin Only)
- GET `/api/dashboard/stats/` - Get dashboard statistics

## User Workflow

### Patient Flow
1. Register as a patient (auto-approved)
2. Login to the system
3. Browse available doctors
4. Filter by specialty or search by name
5. View doctor's profile and ratings
6. Select a date and available time slot
7. Book an appointment
8. View and manage appointments

### Doctor Flow
1. Register as a doctor with credentials
2. Wait for admin approval
3. Login after approval
4. Set availability schedule
5. View pending appointments
6. Confirm/Reject appointments
7. Complete appointments with notes

### Admin Flow
1. Login with admin credentials
2. View system statistics
3. Approve pending doctors
4. Manage users (approve/block)
5. Add/manage medical specialties
6. Monitor all system activities

## Project Structure

```
med-link/
├── backend/
│   └── med_link/
│       ├── api/
│       │   ├── models.py          # Database models
│       │   ├── serializers.py     # DRF serializers
│       │   ├── views.py           # API views
│       │   ├── urls.py            # API routes
│       │   ├── admin.py           # Admin panel config
│       │   └── permissions.py     # Custom permissions
│       ├── med_link/
│       │   ├── settings.py        # Django settings
│       │   └── urls.py            # Main URL config
│       └── manage.py
│
└── frontend/
    └── med-link/
        ├── src/
        │   ├── components/        # React components
        │   ├── pages/             # Page components
        │   │   ├── patient/       # Patient dashboard
        │   │   ├── doctor/        # Doctor dashboard
        │   │   └── admin/         # Admin dashboard
        │   ├── services/          # API services
        │   ├── store/             # Redux store
        │   ├── App.jsx            # Main App component
        │   └── main.jsx           # Entry point
        ├── tailwind.config.js
        └── package.json
```

## Features in Detail

### Authentication & Authorization
- JWT token-based authentication
- Automatic token refresh
- Role-based route protection
- Doctor approval workflow

### Doctor Management
- Complete profile with specialty
- License verification
- Availability scheduling by day/time
- Rating system

### Appointment System
- Real-time slot availability checking
- Double booking prevention
- Status tracking (pending, confirmed, completed, cancelled)
- Doctor notes support

### Admin Dashboard
- System statistics overview
- User management
- Doctor approval system
- Specialty management

## Environment Variables

Create a `.env` file in the frontend directory for API configuration:

```env
VITE_API_URL=http://localhost:8000/api/
```

## Future Enhancements

- Email notifications
- Payment integration
- Video consultation
- Prescription management
- Patient medical records
- Advanced search and filters
- Mobile responsive improvements
- Analytics and reporting

## License

This project is developed for educational purposes.

## Support

For issues and questions, please create an issue in the repository.
