import { Clock, AlertCircle } from 'lucide-react';
import { Link } from 'react-router-dom';

const PendingApproval = () => {
  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-primary-50 to-primary-100">
      <div className="max-w-md w-full mx-4">
        <div className="bg-white rounded-2xl shadow-xl p-8 text-center">
          <div className="inline-flex items-center justify-center w-20 h-20 bg-yellow-100 rounded-full mb-6">
            <Clock className="w-10 h-10 text-yellow-600" />
          </div>
          
          <h2 className="text-2xl font-bold text-gray-900 mb-4">
            Account Pending Approval
          </h2>
          
          <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 mb-6">
            <div className="flex items-start gap-3">
              <AlertCircle className="w-5 h-5 text-yellow-600 mt-0.5" />
              <p className="text-sm text-gray-700 text-left">
                Your doctor account is currently pending admin approval. You will receive
                an email notification once your account has been reviewed and approved.
              </p>
            </div>
          </div>

          <p className="text-gray-600 mb-6">
            This usually takes 24-48 hours. Thank you for your patience!
          </p>

          <Link to="/login" className="btn-secondary inline-block">
            Back to Login
          </Link>
        </div>
      </div>
    </div>
  );
};

export default PendingApproval;
