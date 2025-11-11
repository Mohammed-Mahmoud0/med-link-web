from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Doctor, Patient, Specialty, DoctorAvailability, Appointment, Review


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_approved', 'is_active')
    list_filter = ('role', 'is_approved', 'is_active', 'is_staff')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-created_at',)
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Additional Info', {
            'fields': ('role', 'phone', 'date_of_birth', 'address', 'profile_picture', 'is_approved')
        }),
    )
    
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Additional Info', {
            'fields': ('role', 'phone', 'email', 'first_name', 'last_name', 'is_approved')
        }),
    )
    
    actions = ['approve_users', 'block_users']
    
    def approve_users(self, request, queryset):
        queryset.update(is_approved=True)
        self.message_user(request, f"{queryset.count()} user(s) approved successfully.")
    approve_users.short_description = "Approve selected users"
    
    def block_users(self, request, queryset):
        queryset.update(is_approved=False, is_active=False)
        self.message_user(request, f"{queryset.count()} user(s) blocked successfully.")
    block_users.short_description = "Block selected users"


@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon', 'created_at')
    search_fields = ('name',)
    ordering = ('name',)


class DoctorAvailabilityInline(admin.TabularInline):
    model = DoctorAvailability
    extra = 1


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('get_full_name', 'specialty', 'license_number', 'years_of_experience', 
                    'consultation_fee', 'rating', 'is_approved')
    list_filter = ('specialty', 'user__is_approved')
    search_fields = ('user__first_name', 'user__last_name', 'license_number')
    ordering = ('-rating', 'user__first_name')
    inlines = [DoctorAvailabilityInline]
    
    def get_full_name(self, obj):
        return obj.user.get_full_name()
    get_full_name.short_description = 'Doctor Name'
    
    def is_approved(self, obj):
        return obj.user.is_approved
    is_approved.boolean = True
    is_approved.short_description = 'Approved'


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('get_full_name', 'blood_group', 'gender', 'emergency_contact')
    list_filter = ('blood_group', 'gender')
    search_fields = ('user__first_name', 'user__last_name', 'emergency_contact')
    ordering = ('user__first_name',)
    
    def get_full_name(self, obj):
        return obj.user.get_full_name()
    get_full_name.short_description = 'Patient Name'


@admin.register(DoctorAvailability)
class DoctorAvailabilityAdmin(admin.ModelAdmin):
    list_display = ('doctor', 'get_day', 'start_time', 'end_time', 'slot_duration', 'is_available')
    list_filter = ('day_of_week', 'is_available')
    search_fields = ('doctor__user__first_name', 'doctor__user__last_name')
    ordering = ('doctor', 'day_of_week', 'start_time')
    
    def get_day(self, obj):
        return obj.get_day_of_week_display()
    get_day.short_description = 'Day'


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('get_patient', 'get_doctor', 'appointment_date', 'appointment_time', 
                    'status', 'created_at')
    list_filter = ('status', 'appointment_date')
    search_fields = ('patient__user__first_name', 'patient__user__last_name',
                    'doctor__user__first_name', 'doctor__user__last_name')
    ordering = ('-appointment_date', '-appointment_time')
    date_hierarchy = 'appointment_date'
    
    def get_patient(self, obj):
        return obj.patient.user.get_full_name()
    get_patient.short_description = 'Patient'
    
    def get_doctor(self, obj):
        return obj.doctor.user.get_full_name()
    get_doctor.short_description = 'Doctor'
    
    actions = ['confirm_appointments', 'cancel_appointments']
    
    def confirm_appointments(self, request, queryset):
        queryset.update(status='confirmed')
        self.message_user(request, f"{queryset.count()} appointment(s) confirmed.")
    confirm_appointments.short_description = "Confirm selected appointments"
    
    def cancel_appointments(self, request, queryset):
        queryset.update(status='cancelled')
        self.message_user(request, f"{queryset.count()} appointment(s) cancelled.")
    cancel_appointments.short_description = "Cancel selected appointments"


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('get_patient', 'get_doctor', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('patient__user__first_name', 'patient__user__last_name',
                    'doctor__user__first_name', 'doctor__user__last_name')
    ordering = ('-created_at',)
    
    def get_patient(self, obj):
        return obj.patient.user.get_full_name()
    get_patient.short_description = 'Patient'
    
    def get_doctor(self, obj):
        return obj.doctor.user.get_full_name()
    get_doctor.short_description = 'Doctor'


# Customize admin site
admin.site.site_header = "MedLink Administration"
admin.site.site_title = "MedLink Admin"
admin.site.index_title = "Welcome to MedLink Administration"
