import React, { useState, useEffect } from 'react';
import { X, PlayCircle } from 'lucide-react';
import { validationAPI, filesAPI } from '../../services/api';
import toast from 'react-hot-toast';

export default function RunValidationModal({ isOpen, onClose, onSuccess }) {
  const [loading, setLoading] = useState(false);
  const [files, setFiles] = useState([]);
  const [schemas, setSchemas] = useState([]);
  const [formData, setFormData] = useState({
    file_id: '',
    schema_id: '',
  });

  useEffect(() => {
    if (isOpen) {
      loadData();
    }
  }, [isOpen]);

  const loadData = async () => {
    try {
      const [filesRes, schemasRes] = await Promise.all([
        filesAPI.list(),
        validationAPI.schemas.list()
      ]);
      setFiles(filesRes.data.results || []);
      setSchemas(schemasRes.data.results || []);
    } catch (error) {
      toast.error('Failed to load data');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const response = await validationAPI.results.run({
        file: formData.file_id,
        schema: formData.schema_id
      });
      toast.success('Validation started! Check results page.');
      onSuccess(response.data);
      onClose();
      setFormData({ file_id: '', schema_id: '' });
    } catch (error) {
      toast.error('Failed to run validation');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-xl shadow-2xl w-full max-w-md p-6 animate-slide-up">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-2xl font-bold">Run Validation</h2>
          <button onClick={onClose} className="p-2 hover:bg-gray-100 rounded-lg">
            <X className="w-5 h-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          {/* Select File */}
          <div>
            <label className="label">Select File *</label>
            <select
              className="input"
              value={formData.file_id}
              onChange={(e) => setFormData({ ...formData, file_id: e.target.value })}
              required
            >
              <option value="">Choose a file...</option>
              {files.map(file => (
                <option key={file.id} value={file.id}>
                  {file.original_filename} ({file.total_rows} rows)
                </option>
              ))}
            </select>
          </div>

          {/* Select Schema */}
          <div>
            <label className="label">Select Validation Schema *</label>
            <select
              className="input"
              value={formData.schema_id}
              onChange={(e) => setFormData({ ...formData, schema_id: e.target.value })}
              required
            >
              <option value="">Choose a schema...</option>
              {schemas.map(schema => (
                <option key={schema.id} value={schema.id}>
                  {schema.name}
                </option>
              ))}
            </select>
          </div>

          {/* Info */}
          {formData.file_id && formData.schema_id && (
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
              <p className="text-sm text-blue-800">
                <PlayCircle className="w-4 h-4 inline mr-2" />
                Ready to validate! This may take a few moments.
              </p>
            </div>
          )}

          {/* Actions */}
          <div className="flex gap-3 pt-4">
            <button type="button" onClick={onClose} className="flex-1 btn btn-secondary">
              Cancel
            </button>
            <button type="submit" disabled={loading} className="flex-1 btn btn-primary">
              {loading ? 'Running...' : 'Run Validation'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
