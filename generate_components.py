#!/usr/bin/env python3
"""
Generate remaining React components for Excel Validator App
"""
import os

# Base directory
BASE_DIR = "/mnt/user-data/outputs/excel-validator-app/frontend/src"

# Component templates
COMPONENTS = {
    "pages/Auth/Register.jsx": '''import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuthStore } from '../../store';
import toast from 'react-hot-toast';
import { UserPlus } from 'lucide-react';

export default function Register() {
  const navigate = useNavigate();
  const { register, isLoading } = useAuthStore();
  const [formData, setFormData] = useState({
    username: '',
    email: '',
    password: '',
    password_confirm: '',
    first_name: '',
    last_name: '',
  });

  const handleSubmit = async (e) => {
    e.preventDefault();
    const result = await register(formData);
    if (result.success) {
      toast.success('Registration successful!');
      navigate('/');
    } else {
      toast.error('Registration failed');
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 to-primary-100 flex items-center justify-center p-4">
      <div className="max-w-md w-full bg-white rounded-2xl shadow-xl p-8">
        <h1 className="text-3xl font-bold mb-6">Create Account</h1>
        <form onSubmit={handleSubmit} className="space-y-4">
          <input
            type="text"
            name="username"
            placeholder="Username"
            className="input"
            onChange={(e) => setFormData({...formData, username: e.target.value})}
            required
          />
          <input
            type="email"
            name="email"
            placeholder="Email"
            className="input"
            onChange={(e) => setFormData({...formData, email: e.target.value})}
            required
          />
          <input
            type="password"
            name="password"
            placeholder="Password"
            className="input"
            onChange={(e) => setFormData({...formData, password: e.target.value})}
            required
          />
          <input
            type="password"
            name="password_confirm"
            placeholder="Confirm Password"
            className="input"
            onChange={(e) => setFormData({...formData, password_confirm: e.target.value})}
            required
          />
          <button type="submit" className="w-full btn btn-primary" disabled={isLoading}>
            {isLoading ? 'Creating...' : 'Sign Up'}
          </button>
        </form>
        <p className="mt-4 text-center">
          Already have an account? <Link to="/login" className="text-primary-600">Sign In</Link>
        </p>
      </div>
    </div>
  );
}
''',

    "pages/Dashboard/index.jsx": '''import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { filesAPI, validationAPI } from '../../services/api';
import { FileText, CheckCircle, XCircle, Clock } from 'lucide-react';

export default function Dashboard() {
  const [stats, setStats] = useState({
    totalFiles: 0,
    totalValidations: 0,
    recentFiles: [],
  });

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      const filesRes = await filesAPI.list({ page_size: 5 });
      const validationsRes = await validationAPI.results.list({ page_size: 5 });
      
      setStats({
        totalFiles: filesRes.data.count || 0,
        totalValidations: validationsRes.data.count || 0,
        recentFiles: filesRes.data.results || [],
      });
    } catch (error) {
      console.error('Error loading dashboard:', error);
    }
  };

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">Dashboard</h1>
      
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600 text-sm">Total Files</p>
              <p className="text-3xl font-bold mt-2">{stats.totalFiles}</p>
            </div>
            <FileText className="w-12 h-12 text-primary-600" />
          </div>
        </div>
        
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600 text-sm">Validations</p>
              <p className="text-3xl font-bold mt-2">{stats.totalValidations}</p>
            </div>
            <CheckCircle className="w-12 h-12 text-success-600" />
          </div>
        </div>
        
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600 text-sm">Status</p>
              <p className="text-xl font-bold mt-2 text-success-600">Active</p>
            </div>
            <Clock className="w-12 h-12 text-primary-600" />
          </div>
        </div>
      </div>

      <div className="card">
        <h2 className="text-xl font-bold mb-4">Recent Files</h2>
        <div className="space-y-3">
          {stats.recentFiles.map((file) => (
            <Link
              key={file.id}
              to={`/files/${file.id}`}
              className="block p-4 border rounded-lg hover:bg-gray-50 transition"
            >
              <div className="flex items-center justify-between">
                <div>
                  <p className="font-medium">{file.original_filename}</p>
                  <p className="text-sm text-gray-600">
                    {file.total_rows} rows · {file.total_columns} columns
                  </p>
                </div>
                <span className={`px-3 py-1 rounded-full text-sm ${
                  file.status === 'completed' ? 'bg-success-100 text-success-700' :
                  file.status === 'processing' ? 'bg-primary-100 text-primary-700' :
                  'bg-gray-100 text-gray-700'
                }`}>
                  {file.status}
                </span>
              </div>
            </Link>
          ))}
        </div>
      </div>
    </div>
  );
}
''',

    "pages/Files/index.jsx": '''import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { filesAPI } from '../../services/api';
import { useFilesStore } from '../../store';
import toast from 'react-hot-toast';
import { Upload, File, Trash2 } from 'lucide-react';

export default function Files() {
  const navigate = useNavigate();
  const { files, setFiles } = useFilesStore();
  const [uploading, setUploading] = useState(false);

  useEffect(() => {
    loadFiles();
  }, []);

  const loadFiles = async () => {
    try {
      const response = await filesAPI.list();
      setFiles(response.data.results);
    } catch (error) {
      toast.error('Failed to load files');
    }
  };

  const handleUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);
    formData.append('has_header', 'true');

    setUploading(true);
    try {
      const response = await filesAPI.upload(formData);
      toast.success('File uploaded successfully!');
      loadFiles();
    } catch (error) {
      toast.error('Upload failed');
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold">Files</h1>
        <label className="btn btn-primary cursor-pointer">
          <Upload className="w-5 h-5 mr-2" />
          Upload File
          <input
            type="file"
            accept=".xlsx,.xls,.csv"
            onChange={handleUpload}
            className="hidden"
          />
        </label>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {files.map((file) => (
          <div
            key={file.id}
            className="card cursor-pointer hover:shadow-lg transition"
            onClick={() => navigate(`/files/${file.id}`)}
          >
            <File className="w-12 h-12 text-primary-600 mb-4" />
            <h3 className="font-semibold text-lg mb-2">{file.original_filename}</h3>
            <p className="text-sm text-gray-600">
              {file.total_rows} rows · {file.total_columns} columns
            </p>
            <p className="text-xs text-gray-500 mt-2">
              Uploaded {new Date(file.created_at).toLocaleDateString()}
            </p>
          </div>
        ))}
      </div>
    </div>
  );
}
''',

    "components/layout/DashboardLayout.jsx": '''import React from 'react';
import { Outlet, Link, useNavigate } from 'react-router-dom';
import { useAuthStore } from '../../store';
import { 
  Home, FileText, CheckSquare, GitBranch, Settings, LogOut, Menu 
} from 'lucide-react';

export default function DashboardLayout() {
  const navigate = useNavigate();
  const { user, logout } = useAuthStore();

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  const navigation = [
    { name: 'Dashboard', href: '/', icon: Home },
    { name: 'Files', href: '/files', icon: FileText },
    { name: 'Validation', href: '/validation/schemas', icon: CheckSquare },
    { name: 'Mapping', href: '/mapping/templates', icon: GitBranch },
    { name: 'Settings', href: '/settings', icon: Settings },
  ];

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex items-center">
              <h1 className="text-xl font-bold text-primary-600">Excel Validator</h1>
            </div>
            <div className="flex items-center space-x-4">
              <span className="text-sm text-gray-700">Welcome, {user?.username}</span>
              <button onClick={handleLogout} className="btn btn-secondary">
                <LogOut className="w-4 h-4 mr-2" />
                Logout
              </button>
            </div>
          </div>
        </div>
      </nav>

      <div className="flex">
        <aside className="w-64 bg-white min-h-screen shadow-sm">
          <nav className="p-4 space-y-2">
            {navigation.map((item) => (
              <Link
                key={item.name}
                to={item.href}
                className="flex items-center px-4 py-3 text-gray-700 hover:bg-primary-50 hover:text-primary-600 rounded-lg transition"
              >
                <item.icon className="w-5 h-5 mr-3" />
                {item.name}
              </Link>
            ))}
          </nav>
        </aside>

        <main className="flex-1 p-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
''',

    "components/layout/AuthLayout.jsx": '''import React from 'react';
import { Outlet } from 'react-router-dom';

export default function AuthLayout() {
  return (
    <div className="min-h-screen bg-gray-50">
      <Outlet />
    </div>
  );
}
''',
}

# Create all components
for path, content in COMPONENTS.items():
    full_path = os.path.join(BASE_DIR, path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, 'w') as f:
        f.write(content)
    print(f"Created: {path}")

print(f"\\nCreated {len(COMPONENTS)} React components!")
