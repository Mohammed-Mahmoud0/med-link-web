import { useState, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { logout } from '../../store/authSlice';
import { useNavigate } from 'react-router-dom';
import { 
  Users, Calendar, Activity, LogOut, Stethoscope, 
  CheckCircle, XCircle, UserCheck, UserX 
} from 'lucide-react';
import { usersAPI, dashboardAPI, specialtiesAPI } from '../../services/api';
import { toast } from 'react-toastify';

const AdminDashboard = () => {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { user } = useSelector((state) => state.auth);

  const [activeTab, setActiveTab] = useState('dashboard');
  const [stats, setStats] = useState(null);
  const [users, setUsers] = useState([]);
  const [pendingDoctors, setPendingDoctors] = useState([]);
  const [specialties, setSpecialties] = useState([]);
  const [newSpecialty, setNewSpecialty] = useState({ name: '', description: '' });
  const [showSpecialtyForm, setShowSpecialtyForm] = useState(false);

  useEffect(() => {
    fetchDashboardStats();
    fetchUsers();
    fetchPendingDoctors();
    fetchSpecialties();
  }, []);

  const fetchDashboardStats = async () => {
    try {
      const response = await dashboardAPI.getStats();
      setStats(response.data);
    } catch (error) {
      console.error(error);
    }
  };

  const fetchUsers = async () => {
    try {
      const response = await usersAPI.getAll();
      setUsers(response.data);
    } catch (error) {
      console.error(error);
    }
  };

  const fetchPendingDoctors = async () => {
    try {
      const response = await usersAPI.getPendingDoctors();
      setPendingDoctors(response.data);
    } catch (error) {
      console.error(error);
    }
  };

  const fetchSpecialties = async () => {
    try {
      const response = await specialtiesAPI.getAll();
      setSpecialties(response.data);
    } catch (error) {
      console.error(error);
    }
  };

  const handleApproveUser = async (userId) => {
    try {
      await usersAPI.approve(userId);
      toast.success('User approved successfully');
      fetchUsers();
      fetchPendingDoctors();
      fetchDashboardStats();
    } catch (error) {
      toast.error('Failed to approve user');
    }
  };

  const handleBlockUser = async (userId) => {
    if (!window.confirm('Are you sure you want to block this user?')) {
      return;
    }
    try {
      await usersAPI.block(userId);
      toast.success('User blocked successfully');
      fetchUsers();
      fetchDashboardStats();
    } catch (error) {
      toast.error('Failed to block user');
    }
  };

  const handleAddSpecialty = async (e) => {
    e.preventDefault();
    try {
      await specialtiesAPI.create(newSpecialty);
      toast.success('Specialty added successfully');
      setNewSpecialty({ name: '', description: '' });
      setShowSpecialtyForm(false);
      fetchSpecialties();
    } catch (error) {
      toast.error('Failed to add specialty');
    }
  };

  const handleLogout = () => {
    dispatch(logout());
    navigate('/login');
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex justify-between items-center">
            <div className="flex items-center gap-3">
              <Stethoscope className="w-8 h-8 text-primary-600" />
              <h1 className="text-2xl font-bold text-gray-900">MedLink - Admin Portal</h1>
            </div>
            <div className="flex items-center gap-4">
              <div className="text-right">
                <p className="text-sm font-medium text-gray-900">{user?.first_name} {user?.last_name}</p>
                <p className="text-xs text-gray-500">Administrator</p>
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
              onClick={() => setActiveTab('dashboard')}
              className={`py-4 px-1 border-b-2 font-medium text-sm ${
                activeTab === 'dashboard'
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
            >
              <Activity className="inline-block mr-2" size={18} />
              Dashboard
            </button>
            <button
              onClick={() => setActiveTab('pending')}
              className={`py-4 px-1 border-b-2 font-medium text-sm ${
                activeTab === 'pending'
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
            >
              <UserCheck className="inline-block mr-2" size={18} />
              Pending Approvals ({pendingDoctors.length})
            </button>
            <button
              onClick={() => setActiveTab('users')}
              className={`py-4 px-1 border-b-2 font-medium text-sm ${
                activeTab === 'users'
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
            >
              <Users className="inline-block mr-2" size={18} />
              All Users
            </button>
            <button
              onClick={() => setActiveTab('specialties')}
              className={`py-4 px-1 border-b-2 font-medium text-sm ${
                activeTab === 'specialties'
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
            >
              <Stethoscope className="inline-block mr-2" size={18} />
              Specialties
            </button>
          </nav>
        </div>

        {/* Dashboard Tab */}
        {activeTab === 'dashboard' && stats && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              <div className="card">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600">Total Patients</p>
                    <p className="text-3xl font-bold text-gray-900 mt-2">{stats.total_patients}</p>
                  </div>
                  <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center">
                    <Users className="w-6 h-6 text-blue-600" />
                  </div>
                </div>
              </div>

              <div className="card">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600">Total Doctors</p>
                    <p className="text-3xl font-bold text-gray-900 mt-2">{stats.total_doctors}</p>
                  </div>
                  <div className="w-12 h-12 bg-green-100 rounded-full flex items-center justify-center">
                    <Stethoscope className="w-6 h-6 text-green-600" />
                  </div>
                </div>
              </div>

              <div className="card">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600">Pending Doctors</p>
                    <p className="text-3xl font-bold text-gray-900 mt-2">{stats.pending_doctors}</p>
                  </div>
                  <div className="w-12 h-12 bg-yellow-100 rounded-full flex items-center justify-center">
                    <UserCheck className="w-6 h-6 text-yellow-600" />
                  </div>
                </div>
              </div>

              <div className="card">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600">Total Appointments</p>
                    <p className="text-3xl font-bold text-gray-900 mt-2">{stats.total_appointments}</p>
                  </div>
                  <div className="w-12 h-12 bg-purple-100 rounded-full flex items-center justify-center">
                    <Calendar className="w-6 h-6 text-purple-600" />
                  </div>
                </div>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="card">
                <p className="text-sm text-gray-600">Pending Appointments</p>
                <p className="text-2xl font-bold text-yellow-600 mt-2">{stats.pending_appointments}</p>
              </div>
              <div className="card">
                <p className="text-sm text-gray-600">Confirmed Appointments</p>
                <p className="text-2xl font-bold text-green-600 mt-2">{stats.confirmed_appointments}</p>
              </div>
              <div className="card">
                <p className="text-sm text-gray-600">Completed Appointments</p>
                <p className="text-2xl font-bold text-blue-600 mt-2">{stats.completed_appointments}</p>
              </div>
            </div>
          </div>
        )}

        {/* Pending Approvals Tab */}
        {activeTab === 'pending' && (
          <div className="space-y-4">
            {pendingDoctors.length === 0 ? (
              <div className="card text-center py-12">
                <UserCheck className="w-16 h-16 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-600">No pending doctor approvals</p>
              </div>
            ) : (
              pendingDoctors.map((doctor) => (
                <div key={doctor.id} className="card">
                  <div className="flex justify-between items-start">
                    <div>
                      <h3 className="font-semibold text-lg text-gray-900">
                        Dr. {doctor.first_name} {doctor.last_name}
                      </h3>
                      <p className="text-sm text-gray-600 mt-1">{doctor.email}</p>
                      <p className="text-sm text-gray-600">Phone: {doctor.phone}</p>
                      <div className="mt-2">
                        <span className="inline-block px-2 py-1 bg-yellow-100 text-yellow-800 text-xs rounded">
                          Pending Approval
                        </span>
                      </div>
                    </div>
                    <div className="flex gap-2">
                      <button
                        onClick={() => handleApproveUser(doctor.id)}
                        className="btn-primary text-sm flex items-center gap-1"
                      >
                        <CheckCircle size={16} />
                        Approve
                      </button>
                      <button
                        onClick={() => handleBlockUser(doctor.id)}
                        className="btn-danger text-sm flex items-center gap-1"
                      >
                        <XCircle size={16} />
                        Reject
                      </button>
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        )}

        {/* All Users Tab */}
        {activeTab === 'users' && (
          <div className="space-y-4">
            {users.map((user) => (
              <div key={user.id} className="card">
                <div className="flex justify-between items-start">
                  <div>
                    <h3 className="font-semibold text-lg text-gray-900">
                      {user.first_name} {user.last_name}
                    </h3>
                    <p className="text-sm text-gray-600 mt-1">{user.email}</p>
                    <div className="flex items-center gap-2 mt-2">
                      <span className={`inline-block px-2 py-1 text-xs rounded ${
                        user.role === 'admin' ? 'bg-purple-100 text-purple-800' :
                        user.role === 'doctor' ? 'bg-green-100 text-green-800' :
                        'bg-blue-100 text-blue-800'
                      }`}>
                        {user.role}
                      </span>
                      {user.is_approved ? (
                        <span className="inline-block px-2 py-1 bg-green-100 text-green-800 text-xs rounded">
                          Approved
                        </span>
                      ) : (
                        <span className="inline-block px-2 py-1 bg-yellow-100 text-yellow-800 text-xs rounded">
                          Pending
                        </span>
                      )}
                      {!user.is_active && (
                        <span className="inline-block px-2 py-1 bg-red-100 text-red-800 text-xs rounded">
                          Blocked
                        </span>
                      )}
                    </div>
                  </div>
                  <div className="flex gap-2">
                    {!user.is_approved && (
                      <button
                        onClick={() => handleApproveUser(user.id)}
                        className="btn-primary text-sm"
                      >
                        Approve
                      </button>
                    )}
                    {user.is_active && (
                      <button
                        onClick={() => handleBlockUser(user.id)}
                        className="btn-danger text-sm"
                      >
                        Block
                      </button>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Specialties Tab */}
        {activeTab === 'specialties' && (
          <div className="space-y-6">
            <div className="flex justify-between items-center">
              <h2 className="text-xl font-bold text-gray-900">Medical Specialties</h2>
              <button
                onClick={() => setShowSpecialtyForm(!showSpecialtyForm)}
                className="btn-primary"
              >
                Add Specialty
              </button>
            </div>

            {showSpecialtyForm && (
              <div className="card">
                <h3 className="text-lg font-semibold mb-4">Add New Specialty</h3>
                <form onSubmit={handleAddSpecialty} className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Specialty Name
                    </label>
                    <input
                      type="text"
                      value={newSpecialty.name}
                      onChange={(e) => setNewSpecialty({ ...newSpecialty, name: e.target.value })}
                      required
                      className="input-field"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Description
                    </label>
                    <textarea
                      value={newSpecialty.description}
                      onChange={(e) => setNewSpecialty({ ...newSpecialty, description: e.target.value })}
                      rows="3"
                      className="input-field"
                    />
                  </div>
                  <div className="flex gap-4">
                    <button type="submit" className="btn-primary">
                      Add Specialty
                    </button>
                    <button
                      type="button"
                      onClick={() => setShowSpecialtyForm(false)}
                      className="btn-secondary"
                    >
                      Cancel
                    </button>
                  </div>
                </form>
              </div>
            )}

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {specialties.map((specialty) => (
                <div key={specialty.id} className="card">
                  <h3 className="font-semibold text-gray-900">{specialty.name}</h3>
                  {specialty.description && (
                    <p className="text-sm text-gray-600 mt-2">{specialty.description}</p>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default AdminDashboard;
