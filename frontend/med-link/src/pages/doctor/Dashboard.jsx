import { useState, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { logout } from '../../store/authSlice';
import { useNavigate } from 'react-router-dom';
import { 
  Calendar, LogOut, User, Activity, Clock, CheckCircle, 
  XCircle, Stethoscope, Plus 
} from 'lucide-react';
import { appointmentsAPI, availabilityAPI } from '../../services/api';
import { toast } from 'react-toastify';

const DoctorDashboard = () => {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { user } = useSelector((state) => state.auth);

  const [activeTab, setActiveTab] = useState('appointments');
  const [appointments, setAppointments] = useState([]);
  const [availability, setAvailability] = useState([]);
  const [showAvailabilityForm, setShowAvailabilityForm] = useState(false);
  const [availabilityForm, setAvailabilityForm] = useState({
    day_of_week: '',
    start_time: '',
    end_time: '',
    slot_duration: '30',
  });

  useEffect(() => {
    fetchAppointments();
    fetchAvailability();
  }, []);

  const fetchAppointments = async () => {
    try {
      const response = await appointmentsAPI.getAll();
      setAppointments(response.data);
    } catch (error) {
      console.error(error);
    }
  };

  const fetchAvailability = async () => {
    try {
      const response = await availabilityAPI.getAll();
      setAvailability(response.data);
    } catch (error) {
      console.error(error);
    }
  };

  const handleConfirmAppointment = async (id) => {
    try {
      await appointmentsAPI.confirm(id);
      toast.success('Appointment confirmed');
      fetchAppointments();
    } catch (error) {
      toast.error('Failed to confirm appointment');
    }
  };

  const handleRejectAppointment = async (id) => {
    try {
      await appointmentsAPI.reject(id);
      toast.success('Appointment rejected');
      fetchAppointments();
    } catch (error) {
      toast.error('Failed to reject appointment');
    }
  };

  const handleCompleteAppointment = async (id) => {
    const notes = prompt('Enter consultation notes (optional):');
    try {
      await appointmentsAPI.complete(id, notes || '');
      toast.success('Appointment marked as completed');
      fetchAppointments();
    } catch (error) {
      toast.error('Failed to complete appointment');
    }
  };

  const handleAddAvailability = async (e) => {
    e.preventDefault();
    
    // Validate and format the data
    const formattedData = {
      day_of_week: parseInt(availabilityForm.day_of_week, 10),
      start_time: availabilityForm.start_time,
      end_time: availabilityForm.end_time,
      slot_duration: parseInt(availabilityForm.slot_duration, 10)
    };
    
    // Validate that all fields are filled
    if (formattedData.day_of_week === '' || isNaN(formattedData.day_of_week)) {
      toast.error('Please select a day of the week');
      return;
    }
    if (!formattedData.start_time) {
      toast.error('Please enter a start time');
      return;
    }
    if (!formattedData.end_time) {
      toast.error('Please enter an end time');
      return;
    }
    
    try {
      await availabilityAPI.create(formattedData);
      toast.success('Availability added successfully');
      setShowAvailabilityForm(false);
      setAvailabilityForm({
        day_of_week: '',
        start_time: '',
        end_time: '',
        slot_duration: '30',
      });
      fetchAvailability();
    } catch (error) {
      console.error('Error adding availability:', error.response?.data);
      
      // Handle validation errors
      if (error.response?.data) {
        const errorData = error.response.data;
        if (typeof errorData === 'object') {
          const errorMessages = [];
          Object.keys(errorData).forEach(key => {
            if (Array.isArray(errorData[key])) {
              errorMessages.push(`${key}: ${errorData[key].join(', ')}`);
            } else {
              errorMessages.push(`${key}: ${errorData[key]}`);
            }
          });
          toast.error(errorMessages.join('\n') || 'Failed to add availability');
        } else {
          toast.error(errorData.error || errorData.detail || 'Failed to add availability');
        }
      } else {
        toast.error('Failed to add availability');
      }
    }
  };

  const handleLogout = () => {
    dispatch(logout());
    navigate('/login');
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'pending':
        return 'bg-yellow-100 text-yellow-800';
      case 'confirmed':
        return 'bg-green-100 text-green-800';
      case 'completed':
        return 'bg-blue-100 text-blue-800';
      case 'cancelled':
      case 'rejected':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex justify-between items-center">
            <div className="flex items-center gap-3">
              <Stethoscope className="w-8 h-8 text-primary-600" />
              <h1 className="text-2xl font-bold text-gray-900">MedLink - Doctor Portal</h1>
            </div>
            <div className="flex items-center gap-4">
              <div className="text-right">
                <p className="text-sm font-medium text-gray-900">
                  Dr. {user?.first_name} {user?.last_name}
                </p>
                <p className="text-xs text-gray-500">Doctor</p>
              </div>
              <button onClick={handleLogout} className="btn-secondary flex items-center gap-2">
                <LogOut size={18} />
                <span>Logout</span>
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Tabs */}
        <div className="mb-6 border-b border-gray-200">
          <nav className="flex space-x-8">
            <button
              onClick={() => setActiveTab('appointments')}
              className={`py-4 px-1 border-b-2 font-medium text-sm ${
                activeTab === 'appointments'
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
            >
              <Calendar className="inline-block mr-2" size={18} />
              Appointments
            </button>
            <button
              onClick={() => setActiveTab('availability')}
              className={`py-4 px-1 border-b-2 font-medium text-sm ${
                activeTab === 'availability'
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
            >
              <Clock className="inline-block mr-2" size={18} />
              Availability
            </button>
          </nav>
        </div>

        {/* Appointments Tab */}
        {activeTab === 'appointments' && (
          <div className="space-y-4">
            {appointments.length === 0 ? (
              <div className="card text-center py-12">
                <Calendar className="w-16 h-16 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-600">No appointments yet</p>
              </div>
            ) : (
              appointments.map((appointment) => (
                <div key={appointment.id} className="card">
                  <div className="flex justify-between items-start">
                    <div className="flex-1">
                      <h3 className="font-semibold text-lg text-gray-900">
                        {appointment.patient_name}
                      </h3>
                      <div className="mt-4 space-y-2">
                        <div className="flex items-center gap-2 text-sm">
                          <Calendar size={16} className="text-gray-400" />
                          <span>{new Date(appointment.appointment_date).toLocaleDateString()}</span>
                        </div>
                        <div className="flex items-center gap-2 text-sm">
                          <Clock size={16} className="text-gray-400" />
                          <span>{appointment.appointment_time}</span>
                        </div>
                        {appointment.reason && (
                          <div className="flex items-start gap-2 text-sm">
                            <Activity size={16} className="text-gray-400 mt-0.5" />
                            <span className="text-gray-600">{appointment.reason}</span>
                          </div>
                        )}
                        {appointment.notes && (
                          <div className="bg-blue-50 p-3 rounded-lg mt-2">
                            <p className="text-sm font-medium text-blue-900">Notes:</p>
                            <p className="text-sm text-blue-700">{appointment.notes}</p>
                          </div>
                        )}
                      </div>
                    </div>
                    <div className="text-right space-y-2">
                      <span className={`inline-block px-3 py-1 rounded-full text-xs font-medium ${getStatusColor(appointment.status)}`}>
                        {appointment.status}
                      </span>
                      {appointment.status === 'pending' && (
                        <div className="flex flex-col gap-2">
                          <button
                            onClick={() => handleConfirmAppointment(appointment.id)}
                            className="btn-primary text-sm flex items-center gap-1"
                          >
                            <CheckCircle size={16} />
                            Confirm
                          </button>
                          <button
                            onClick={() => handleRejectAppointment(appointment.id)}
                            className="btn-danger text-sm flex items-center gap-1"
                          >
                            <XCircle size={16} />
                            Reject
                          </button>
                        </div>
                      )}
                      {appointment.status === 'confirmed' && (
                        <button
                          onClick={() => handleCompleteAppointment(appointment.id)}
                          className="btn-primary text-sm w-full"
                        >
                          Mark Complete
                        </button>
                      )}
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        )}

        {/* Availability Tab */}
        {activeTab === 'availability' && (
          <div className="space-y-6">
            <div className="flex justify-between items-center">
              <h2 className="text-xl font-bold text-gray-900">Your Availability Schedule</h2>
              <button
                onClick={() => setShowAvailabilityForm(!showAvailabilityForm)}
                className="btn-primary flex items-center gap-2"
              >
                <Plus size={18} />
                Add Availability
              </button>
            </div>

            {showAvailabilityForm && (
              <div className="card">
                <h3 className="text-lg font-semibold mb-4">Add New Availability</h3>
                <form onSubmit={handleAddAvailability} className="space-y-4">
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Day of Week
                      </label>
                      <select
                        value={availabilityForm.day_of_week}
                        onChange={(e) => setAvailabilityForm({ ...availabilityForm, day_of_week: e.target.value })}
                        required
                        className="input-field"
                      >
                        <option value="">Select Day</option>
                        {days.map((day, index) => (
                          <option key={index} value={index}>{day}</option>
                        ))}
                      </select>
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Slot Duration (minutes)
                      </label>
                      <input
                        type="number"
                        value={availabilityForm.slot_duration}
                        onChange={(e) => setAvailabilityForm({ ...availabilityForm, slot_duration: e.target.value })}
                        required
                        min="15"
                        step="15"
                        className="input-field"
                      />
                    </div>
                  </div>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Start Time
                      </label>
                      <input
                        type="time"
                        value={availabilityForm.start_time}
                        onChange={(e) => setAvailabilityForm({ ...availabilityForm, start_time: e.target.value })}
                        required
                        className="input-field"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        End Time
                      </label>
                      <input
                        type="time"
                        value={availabilityForm.end_time}
                        onChange={(e) => setAvailabilityForm({ ...availabilityForm, end_time: e.target.value })}
                        required
                        className="input-field"
                      />
                    </div>
                  </div>
                  <div className="flex gap-4">
                    <button type="submit" className="btn-primary">
                      Save Availability
                    </button>
                    <button
                      type="button"
                      onClick={() => setShowAvailabilityForm(false)}
                      className="btn-secondary"
                    >
                      Cancel
                    </button>
                  </div>
                </form>
              </div>
            )}

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {availability.map((slot) => (
                <div key={slot.id} className="card">
                  <h3 className="font-semibold text-gray-900">{slot.day_name}</h3>
                  <p className="text-sm text-gray-600 mt-2">
                    {slot.start_time} - {slot.end_time}
                  </p>
                  <p className="text-xs text-gray-500 mt-1">
                    Slot Duration: {slot.slot_duration} minutes
                  </p>
                  <span className={`inline-block mt-2 px-2 py-1 rounded text-xs ${
                    slot.is_available ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                  }`}>
                    {slot.is_available ? 'Available' : 'Unavailable'}
                  </span>
                </div>
              ))}
            </div>

            {availability.length === 0 && !showAvailabilityForm && (
              <div className="card text-center py-12">
                <Clock className="w-16 h-16 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-600">No availability set yet</p>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default DoctorDashboard;
