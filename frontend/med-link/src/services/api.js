import axios from 'axios';

const API_URL = 'http://localhost:8000/api/';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Handle token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const refreshToken = localStorage.getItem('refresh_token');
        const response = await axios.post(`${API_URL}auth/token/refresh/`, {
          refresh: refreshToken,
        });

        const { access } = response.data;
        localStorage.setItem('access_token', access);

        originalRequest.headers.Authorization = `Bearer ${access}`;
        return api(originalRequest);
      } catch (refreshError) {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        localStorage.removeItem('user');
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  register: (data) => api.post('auth/register/', data),
  login: (data) => api.post('auth/login/', data),
  getProfile: () => api.get('auth/profile/'),
  updateProfile: (data) => api.put('auth/profile/update/', data),
};

// Doctors API
export const doctorsAPI = {
  getAll: (params) => api.get('doctors/', { params }),
  getById: (id) => api.get(`doctors/${id}/`),
  update: (id, data) => api.put(`doctors/${id}/`, data),
  getAvailableSlots: (id, date) => api.get(`doctors/${id}/available_slots/`, { params: { date } }),
};

// Patients API
export const patientsAPI = {
  getAll: () => api.get('patients/'),
  getById: (id) => api.get(`patients/${id}/`),
  update: (id, data) => api.put(`patients/${id}/`, data),
};

// Specialties API
export const specialtiesAPI = {
  getAll: () => api.get('specialties/'),
  create: (data) => api.post('specialties/', data),
};

// Appointments API
export const appointmentsAPI = {
  getAll: (params) => api.get('appointments/', { params }),
  getById: (id) => api.get(`appointments/${id}/`),
  create: (data) => api.post('appointments/', data),
  update: (id, data) => api.put(`appointments/${id}/`, data),
  confirm: (id) => api.post(`appointments/${id}/confirm/`),
  reject: (id) => api.post(`appointments/${id}/reject/`),
  cancel: (id) => api.post(`appointments/${id}/cancel/`),
  complete: (id, notes) => api.post(`appointments/${id}/complete/`, { notes }),
};

// Availability API
export const availabilityAPI = {
  getAll: (params) => api.get('availabilities/', { params }),
  create: (data) => api.post('availabilities/', data),
  update: (id, data) => api.put(`availabilities/${id}/`, data),
  delete: (id) => api.delete(`availabilities/${id}/`),
};

// Reviews API
export const reviewsAPI = {
  getAll: (params) => api.get('reviews/', { params }),
  create: (data) => api.post('reviews/', data),
};

// Users API (Admin)
export const usersAPI = {
  getAll: () => api.get('users/'),
  approve: (id) => api.post(`users/${id}/approve/`),
  block: (id) => api.post(`users/${id}/block/`),
  getPendingDoctors: () => api.get('users/pending_doctors/'),
};

// Dashboard API
export const dashboardAPI = {
  getStats: () => api.get('dashboard/stats/'),
};

export default api;
