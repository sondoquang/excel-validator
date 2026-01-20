import React from 'react';
import { useAuthStore } from '../../store';

export default function Settings() {
  const { user } = useAuthStore();

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">Settings</h1>
      
      <div className="card">
        <h2 className="text-xl font-semibold mb-4">Profile Information</h2>
        <div className="space-y-4">
          <div>
            <label className="label">Username</label>
            <input type="text" className="input" value={user?.username || ''} readOnly />
          </div>
          <div>
            <label className="label">Email</label>
            <input type="email" className="input" value={user?.email || ''} readOnly />
          </div>
        </div>
      </div>

      <div className="card">
        <h2 className="text-xl font-semibold mb-4">Application Settings</h2>
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="font-medium">Email Notifications</h3>
              <p className="text-sm text-gray-600">Receive email notifications for validation results</p>
            </div>
            <input type="checkbox" className="toggle" />
          </div>
          <div className="flex items-center justify-between">
            <div>
              <h3 className="font-medium">Auto-validation</h3>
              <p className="text-sm text-gray-600">Automatically validate files after upload</p>
            </div>
            <input type="checkbox" className="toggle" />
          </div>
        </div>
      </div>
    </div>
  );
}
