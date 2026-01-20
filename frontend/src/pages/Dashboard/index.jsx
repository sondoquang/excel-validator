import React, { useEffect, useState } from 'react';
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
