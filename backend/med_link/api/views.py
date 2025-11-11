from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAdminUser
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.db.models import Q, Avg
from datetime import datetime, timedelta, time
from .models import User, Doctor, Patient, Specialty, DoctorAvailability, Appointment, Review
from .serializers import (
    UserSerializer, DoctorSerializer, PatientSerializer, SpecialtySerializer,
    DoctorAvailabilitySerializer, AppointmentSerializer, ReviewSerializer,
    RegisterSerializer, UserProfileSerializer
)
from .permissions import IsAdmin, IsDoctor, IsPatient, IsDoctorOrAdmin, IsPatientOrAdmin


class IsApproved(permissions.BasePermission):
    """Custom permission to check if user is approved"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_approved


@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    """Register a new user (patient or doctor)"""
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        
        # Generate tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'user': UserProfileSerializer(user).data,
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'message': 'Registration successful. Doctors need admin approval to access the system.'
        }, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """Login user and return JWT tokens"""
    username = request.data.get('username')
    password = request.data.get('password')
    
    if not username or not password:
        return Response(
            {'error': 'Please provide both username and password'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    user = authenticate(username=username, password=password)
    
    if user:
        if not user.is_approved:
            return Response(
                {'error': 'Your account is pending approval by admin.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'user': UserProfileSerializer(user).data,
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }, status=status.HTTP_200_OK)
    
    return Response(
        {'error': 'Invalid credentials'},
        status=status.HTTP_401_UNAUTHORIZED
    )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def profile(request):
    """Get current user profile"""
    serializer = UserProfileSerializer(request.user)
    return Response(serializer.data)


@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def update_profile(request):
    """Update current user profile"""
    user = request.user
    serializer = UserProfileSerializer(user, data=request.data, partial=True)
    
    if serializer.is_valid():
        serializer.save()
        
        # Update role-specific profile
        if user.role == 'doctor' and hasattr(user, 'doctor_profile'):
            doctor_data = {k: v for k, v in request.data.items() 
                          if k in ['specialty', 'bio', 'qualification', 'consultation_fee', 'years_of_experience']}
            if doctor_data:
                doctor_serializer = DoctorSerializer(
                    user.doctor_profile, 
                    data=doctor_data, 
                    partial=True
                )
                if doctor_serializer.is_valid():
                    doctor_serializer.save()
        
        elif user.role == 'patient' and hasattr(user, 'patient_profile'):
            patient_data = {k: v for k, v in request.data.items() 
                           if k in ['blood_group', 'gender', 'emergency_contact', 'medical_history', 'allergies']}
            if patient_data:
                patient_serializer = PatientSerializer(
                    user.patient_profile, 
                    data=patient_data, 
                    partial=True
                )
                if patient_serializer.is_valid():
                    patient_serializer.save()
        
        return Response(UserProfileSerializer(user).data)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserViewSet(viewsets.ModelViewSet):
    """ViewSet for User management (Admin only)"""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, IsAdmin]
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """Approve a user (mainly for doctors)"""
        user = self.get_object()
        user.is_approved = True
        user.save()
        return Response({'status': 'User approved'})
    
    @action(detail=True, methods=['post'])
    def block(self, request, pk=None):
        """Block a user"""
        user = self.get_object()
        user.is_approved = False
        user.is_active = False
        user.save()
        return Response({'status': 'User blocked'})
    
    @action(detail=False, methods=['get'])
    def pending_doctors(self, request):
        """Get list of doctors pending approval"""
        doctors = User.objects.filter(role='doctor', is_approved=False)
        serializer = self.get_serializer(doctors, many=True)
        return Response(serializer.data)


class SpecialtyViewSet(viewsets.ModelViewSet):
    """ViewSet for Specialty management"""
    queryset = Specialty.objects.all()
    serializer_class = SpecialtySerializer
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAuthenticated(), IsAdmin()]
        return [AllowAny()]


class DoctorViewSet(viewsets.ModelViewSet):
    """ViewSet for Doctor management"""
    queryset = Doctor.objects.select_related('user', 'specialty').prefetch_related('availability')
    serializer_class = DoctorSerializer
    
    def get_permissions(self):
        if self.action in ['list', 'retrieve', 'search_doctors', 'available_slots']:
            return [AllowAny()]
        elif self.action in ['update', 'partial_update']:
            return [IsAuthenticated(), IsDoctor()]
        return [IsAuthenticated(), IsAdmin()]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter only approved doctors for non-admin users
        if not (self.request.user.is_authenticated and self.request.user.role == 'admin'):
            queryset = queryset.filter(user__is_approved=True, user__is_active=True)
        
        # Filter by specialty
        specialty = self.request.query_params.get('specialty', None)
        if specialty:
            queryset = queryset.filter(specialty__id=specialty)
        
        # Search by name
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(user__first_name__icontains=search) | 
                Q(user__last_name__icontains=search)
            )
        
        return queryset
    
    @action(detail=True, methods=['get'])
    def available_slots(self, request, pk=None):
        """Get available time slots for a doctor on a specific date"""
        doctor = self.get_object()
        date_str = request.query_params.get('date')
        
        if not date_str:
            return Response(
                {'error': 'Date parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return Response(
                {'error': 'Invalid date format. Use YYYY-MM-DD'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get day of week (0=Monday, 6=Sunday)
        day_of_week = date.weekday()
        
        # Debug logging
        print(f"DEBUG: Doctor ID: {doctor.id}, Date: {date}, Day of week: {day_of_week}")
        print(f"DEBUG: All availabilities for doctor: {list(doctor.availability.values('id', 'day_of_week', 'start_time', 'end_time', 'is_available'))}")
        
        # Get doctor's availability for this day
        availabilities = doctor.availability.filter(
            day_of_week=day_of_week,
            is_available=True
        )
        
        print(f"DEBUG: Matching availabilities: {list(availabilities.values('id', 'day_of_week', 'start_time', 'end_time'))}")
        
        if not availabilities.exists():
            return Response({'slots': [], 'debug': {'day_of_week': day_of_week, 'date': date_str}})
        
        # Get existing appointments for this date
        booked_appointments = Appointment.objects.filter(
            doctor=doctor,
            appointment_date=date,
            status__in=['pending', 'confirmed']
        ).values_list('appointment_time', flat=True)
        
        booked_times = set(booked_appointments)
        
        # Generate available slots
        slots = []
        for availability in availabilities:
            current_time = datetime.combine(date, availability.start_time)
            end_datetime = datetime.combine(date, availability.end_time)
            slot_duration = timedelta(minutes=availability.slot_duration)
            
            while current_time + slot_duration <= end_datetime:
                slot_time = current_time.time()
                if slot_time not in booked_times:
                    slots.append({
                        'time': slot_time.strftime('%H:%M'),
                        'available': True
                    })
                current_time += slot_duration
        
        return Response({'date': date_str, 'slots': slots, 'debug': {'day_of_week': day_of_week}})


class PatientViewSet(viewsets.ModelViewSet):
    """ViewSet for Patient management"""
    queryset = Patient.objects.select_related('user')
    serializer_class = PatientSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Patients can only see their own profile
        if self.request.user.role == 'patient':
            queryset = queryset.filter(user=self.request.user)
        
        return queryset


class DoctorAvailabilityViewSet(viewsets.ModelViewSet):
    """ViewSet for Doctor Availability management"""
    queryset = DoctorAvailability.objects.select_related('doctor__user')
    serializer_class = DoctorAvailabilitySerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by doctor
        doctor_id = self.request.query_params.get('doctor', None)
        if doctor_id:
            queryset = queryset.filter(doctor__id=doctor_id)
        
        # Doctors can only manage their own availability
        if self.request.user.role == 'doctor' and hasattr(self.request.user, 'doctor_profile'):
            queryset = queryset.filter(doctor=self.request.user.doctor_profile)
        
        return queryset
    
    def perform_create(self, serializer):
        # Ensure doctor is creating their own availability
        if self.request.user.role == 'doctor' and hasattr(self.request.user, 'doctor_profile'):
            serializer.save(doctor=self.request.user.doctor_profile)
        else:
            serializer.save()


class AppointmentViewSet(viewsets.ModelViewSet):
    """ViewSet for Appointment management"""
    queryset = Appointment.objects.select_related(
        'patient__user', 'doctor__user', 'doctor__specialty'
    ).prefetch_related('patient', 'doctor')
    serializer_class = AppointmentSerializer
    permission_classes = [IsAuthenticated, IsApproved]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        
        # Patients see only their appointments
        if user.role == 'patient' and hasattr(user, 'patient_profile'):
            queryset = queryset.filter(patient=user.patient_profile)
        
        # Doctors see only their appointments
        elif user.role == 'doctor' and hasattr(user, 'doctor_profile'):
            queryset = queryset.filter(doctor=user.doctor_profile)
        
        # Filter by status
        status_filter = self.request.query_params.get('status', None)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        # Filter upcoming appointments
        if self.request.query_params.get('upcoming') == 'true':
            today = datetime.now().date()
            queryset = queryset.filter(
                appointment_date__gte=today,
                status__in=['pending', 'confirmed']
            )
        
        return queryset
    
    def perform_create(self, serializer):
        # Ensure patient is creating their own appointment
        if self.request.user.role == 'patient' and hasattr(self.request.user, 'patient_profile'):
            serializer.save(patient=self.request.user.patient_profile)
        else:
            serializer.save()
    
    @action(detail=True, methods=['post'])
    def confirm(self, request, pk=None):
        """Confirm an appointment (Doctor only)"""
        appointment = self.get_object()
        
        if request.user.role != 'doctor':
            return Response(
                {'error': 'Only doctors can confirm appointments'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        appointment.status = 'confirmed'
        appointment.save()
        
        return Response(AppointmentSerializer(appointment).data)
    
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """Reject an appointment (Doctor only)"""
        appointment = self.get_object()
        
        if request.user.role != 'doctor':
            return Response(
                {'error': 'Only doctors can reject appointments'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        appointment.status = 'rejected'
        appointment.save()
        
        return Response(AppointmentSerializer(appointment).data)
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel an appointment (Patient or Doctor)"""
        appointment = self.get_object()
        
        appointment.status = 'cancelled'
        appointment.save()
        
        return Response(AppointmentSerializer(appointment).data)
    
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Mark appointment as completed and add notes (Doctor only)"""
        appointment = self.get_object()
        
        if request.user.role != 'doctor':
            return Response(
                {'error': 'Only doctors can complete appointments'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        notes = request.data.get('notes', '')
        appointment.status = 'completed'
        appointment.notes = notes
        appointment.save()
        
        return Response(AppointmentSerializer(appointment).data)


class ReviewViewSet(viewsets.ModelViewSet):
    """ViewSet for Review management"""
    queryset = Review.objects.select_related('patient__user', 'doctor__user')
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by doctor
        doctor_id = self.request.query_params.get('doctor', None)
        if doctor_id:
            queryset = queryset.filter(doctor__id=doctor_id)
        
        # Patients see only their reviews
        if self.request.user.role == 'patient' and hasattr(self.request.user, 'patient_profile'):
            queryset = queryset.filter(patient=self.request.user.patient_profile)
        
        return queryset
    
    def perform_create(self, serializer):
        # Ensure patient is creating their own review
        if self.request.user.role == 'patient' and hasattr(self.request.user, 'patient_profile'):
            review = serializer.save(patient=self.request.user.patient_profile)
            
            # Update doctor's rating
            doctor = review.doctor
            reviews = Review.objects.filter(doctor=doctor)
            avg_rating = reviews.aggregate(Avg('rating'))['rating__avg']
            doctor.rating = round(avg_rating, 2) if avg_rating else 0
            doctor.total_reviews = reviews.count()
            doctor.save()
        else:
            serializer.save()


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdmin])
def dashboard_stats(request):
    """Get dashboard statistics (Admin only)"""
    total_patients = Patient.objects.count()
    total_doctors = Doctor.objects.filter(user__is_approved=True).count()
    pending_doctors = Doctor.objects.filter(user__is_approved=False).count()
    total_appointments = Appointment.objects.count()
    pending_appointments = Appointment.objects.filter(status='pending').count()
    confirmed_appointments = Appointment.objects.filter(status='confirmed').count()
    completed_appointments = Appointment.objects.filter(status='completed').count()
    
    return Response({
        'total_patients': total_patients,
        'total_doctors': total_doctors,
        'pending_doctors': pending_doctors,
        'total_appointments': total_appointments,
        'pending_appointments': pending_appointments,
        'confirmed_appointments': confirmed_appointments,
        'completed_appointments': completed_appointments,
    })
