from rest_framework import permissions


class IsAdmin(permissions.BasePermission):
    """Custom permission for admin users"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'admin'


class IsDoctor(permissions.BasePermission):
    """Custom permission for doctor users"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'doctor'


class IsPatient(permissions.BasePermission):
    """Custom permission for patient users"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'patient'


class IsDoctorOrAdmin(permissions.BasePermission):
    """Custom permission for doctor or admin users"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in ['doctor', 'admin']


class IsPatientOrAdmin(permissions.BasePermission):
    """Custom permission for patient or admin users"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in ['patient', 'admin']


class IsOwnerOrAdmin(permissions.BasePermission):
    """Custom permission to only allow owners of an object or admins to edit it"""
    def has_object_permission(self, request, view, obj):
        # Admin has all permissions
        if request.user.role == 'admin':
            return True
        
        # Check if the user is the owner
        if hasattr(obj, 'user'):
            return obj.user == request.user
        
        return False
