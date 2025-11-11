from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from .models import User, Doctor, Patient, Specialty, DoctorAvailability, Appointment, Review
from datetime import datetime, timedelta


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model"""
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True)
    
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password', 'password2', 'first_name', 
                  'last_name', 'role', 'phone', 'date_of_birth', 'address', 
                  'profile_picture', 'is_approved', 'created_at')
        read_only_fields = ('id', 'created_at', 'is_approved')
    
    def validate(self, attrs):
        if attrs.get('password') != attrs.get('password2'):
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(**validated_data)
        
        # Auto-approve admin and patient, doctors need approval
        if user.role in ['admin', 'patient']:
            user.is_approved = True
            user.save()
        
        # Create profile based on role
        if user.role == 'patient':
            Patient.objects.create(user=user)
        
        return user


class SpecialtySerializer(serializers.ModelSerializer):
    """Serializer for Specialty model"""
    class Meta:
        model = Specialty
        fields = '__all__'


class DoctorAvailabilitySerializer(serializers.ModelSerializer):
    """Serializer for Doctor Availability"""
    day_name = serializers.CharField(source='get_day_of_week_display', read_only=True)
    
    class Meta:
        model = DoctorAvailability
        fields = ('id', 'doctor', 'day_of_week', 'day_name', 'start_time', 
                  'end_time', 'slot_duration', 'is_available')
        read_only_fields = ('id', 'doctor')
    
    def validate(self, attrs):
        if attrs.get('start_time') and attrs.get('end_time'):
            if attrs['start_time'] >= attrs['end_time']:
                raise serializers.ValidationError(
                    {"end_time": "End time must be after start time."}
                )
        return attrs


class DoctorSerializer(serializers.ModelSerializer):
    """Serializer for Doctor model"""
    user = UserSerializer(read_only=True)
    user_id = serializers.IntegerField(write_only=True, required=False)
    specialty_name = serializers.CharField(source='specialty.name', read_only=True)
    availability = DoctorAvailabilitySerializer(many=True, read_only=True)
    full_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Doctor
        fields = ('id', 'user', 'user_id', 'specialty', 'specialty_name', 
                  'license_number', 'years_of_experience', 'qualification', 'bio',
                  'consultation_fee', 'rating', 'total_reviews', 'availability', 'full_name')
        read_only_fields = ('id', 'rating', 'total_reviews')
    
    def get_full_name(self, obj):
        return obj.user.get_full_name()


class PatientSerializer(serializers.ModelSerializer):
    """Serializer for Patient model"""
    user = UserSerializer(read_only=True)
    user_id = serializers.IntegerField(write_only=True, required=False)
    full_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Patient
        fields = ('id', 'user', 'user_id', 'blood_group', 'gender', 
                  'emergency_contact', 'medical_history', 'allergies', 'full_name')
        read_only_fields = ('id',)
    
    def get_full_name(self, obj):
        return obj.user.get_full_name()


class AppointmentSerializer(serializers.ModelSerializer):
    """Serializer for Appointment model"""
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    doctor_name = serializers.CharField(source='doctor.user.get_full_name', read_only=True)
    doctor_specialty = serializers.CharField(source='doctor.specialty.name', read_only=True)
    patient_details = PatientSerializer(source='patient', read_only=True)
    doctor_details = DoctorSerializer(source='doctor', read_only=True)
    
    class Meta:
        model = Appointment
        fields = ('id', 'patient', 'patient_name', 'patient_details', 'doctor', 
                  'doctor_name', 'doctor_specialty', 'doctor_details', 'appointment_date',
                  'appointment_time', 'end_time', 'status', 'reason', 'notes', 
                  'created_at', 'updated_at')
        read_only_fields = ('id', 'patient', 'created_at', 'updated_at')
    
    def validate(self, attrs):
        # Check if appointment date is in the past
        if attrs.get('appointment_date'):
            if attrs['appointment_date'] < datetime.now().date():
                raise serializers.ValidationError(
                    {"appointment_date": "Cannot book appointments in the past."}
                )
        
        # Check if time is valid
        if attrs.get('appointment_time') and attrs.get('end_time'):
            if attrs['appointment_time'] >= attrs['end_time']:
                raise serializers.ValidationError(
                    {"end_time": "End time must be after appointment time."}
                )
        
        # Check for double booking (if creating new appointment)
        if not self.instance:
            doctor = attrs.get('doctor')
            app_date = attrs.get('appointment_date')
            app_time = attrs.get('appointment_time')
            
            if doctor and app_date and app_time:
                overlapping = Appointment.objects.filter(
                    doctor=doctor,
                    appointment_date=app_date,
                    appointment_time=app_time,
                    status__in=['pending', 'confirmed']
                ).exists()
                
                if overlapping:
                    raise serializers.ValidationError(
                        {"appointment_time": "This time slot is already booked."}
                    )
        
        return attrs


class ReviewSerializer(serializers.ModelSerializer):
    """Serializer for Review model"""
    patient_name = serializers.CharField(source='patient.user.get_full_name', read_only=True)
    doctor_name = serializers.CharField(source='doctor.user.get_full_name', read_only=True)
    
    class Meta:
        model = Review
        fields = ('id', 'patient', 'patient_name', 'doctor', 'doctor_name', 
                  'appointment', 'rating', 'comment', 'created_at')
        read_only_fields = ('id', 'created_at')
    
    def validate_rating(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError("Rating must be between 1 and 5.")
        return value


class RegisterSerializer(serializers.ModelSerializer):
    """Serializer for user registration"""
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True, label='Confirm Password')
    
    # Additional fields for doctor
    specialty = serializers.IntegerField(write_only=True, required=False, allow_null=True)
    license_number = serializers.CharField(write_only=True, required=False, allow_blank=True)
    years_of_experience = serializers.IntegerField(write_only=True, required=False, allow_null=True)
    qualification = serializers.CharField(write_only=True, required=False, allow_blank=True)
    bio = serializers.CharField(write_only=True, required=False, allow_blank=True)
    consultation_fee = serializers.DecimalField(max_digits=10, decimal_places=2, write_only=True, required=False, allow_null=True)
    
    # Additional fields for patient
    blood_group = serializers.CharField(write_only=True, required=False, allow_blank=True, allow_null=True)
    gender = serializers.CharField(write_only=True, required=False, allow_blank=True, allow_null=True)
    
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password', 'password2', 'first_name', 
                  'last_name', 'role', 'phone', 'date_of_birth', 'address',
                  # Doctor fields
                  'specialty', 'license_number', 'years_of_experience', 
                  'qualification', 'bio', 'consultation_fee',
                  # Patient fields
                  'blood_group', 'gender')
        extra_kwargs = {
            'first_name': {'required': True},
            'last_name': {'required': True},
            'email': {'required': True},
            'phone': {'required': False, 'allow_blank': True},
            'date_of_birth': {'required': False, 'allow_null': True},
            'address': {'required': False, 'allow_blank': True}
        }
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        
        # Validate doctor-specific fields
        if attrs.get('role') == 'doctor':
            required_fields = ['specialty', 'license_number', 'qualification']
            for field in required_fields:
                if not attrs.get(field):
                    raise serializers.ValidationError({field: f"{field} is required for doctors."})
        
        return attrs
    
    def create(self, validated_data):
        # Extract role-specific data
        password2 = validated_data.pop('password2')
        specialty_id = validated_data.pop('specialty', None)
        license_number = validated_data.pop('license_number', None)
        years_of_experience = validated_data.pop('years_of_experience', 0)
        qualification = validated_data.pop('qualification', None)
        bio = validated_data.pop('bio', '')
        consultation_fee = validated_data.pop('consultation_fee', 0.00)
        blood_group = validated_data.pop('blood_group', None)
        gender = validated_data.pop('gender', None)
        
        # Create user
        user = User.objects.create_user(**validated_data)
        
        # Auto-approve patients and admins
        if user.role in ['patient', 'admin']:
            user.is_approved = True
            user.save()
        
        # Create role-specific profile
        if user.role == 'doctor':
            specialty = Specialty.objects.get(id=specialty_id) if specialty_id else None
            Doctor.objects.create(
                user=user,
                specialty=specialty,
                license_number=license_number,
                years_of_experience=years_of_experience,
                qualification=qualification,
                bio=bio,
                consultation_fee=consultation_fee
            )
        elif user.role == 'patient':
            Patient.objects.create(
                user=user,
                blood_group=blood_group,
                gender=gender
            )
        
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    """Serializer for user profile with role-specific data"""
    doctor_profile = DoctorSerializer(read_only=True)
    patient_profile = PatientSerializer(read_only=True)
    
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'role',
                  'phone', 'date_of_birth', 'address', 'profile_picture', 
                  'is_approved', 'created_at', 'doctor_profile', 'patient_profile')
        read_only_fields = ('id', 'username', 'role', 'created_at', 'is_approved')
