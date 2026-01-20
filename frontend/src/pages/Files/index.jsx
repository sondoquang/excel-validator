import React, { useEffect, useState } from 'react';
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
