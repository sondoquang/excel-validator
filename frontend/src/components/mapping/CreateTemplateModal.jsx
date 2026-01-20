import React, { useState } from 'react';
import { X } from 'lucide-react';
import { mappingAPI } from '../../services/api';
import toast from 'react-hot-toast';

export default function CreateTemplateModal({ isOpen, onClose, onSuccess }) {
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    target_schema: {
      columns: []
    }
  });

  const [targetColumns, setTargetColumns] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      // Parse target columns
      const columns = targetColumns
        .split(',')
        .map(c => c.trim())
        .filter(c => c.length > 0);

      const payload = {
        ...formData,
        target_schema: { columns }
      };

      const response = await mappingAPI.templates.create(payload);
      toast.success('Template created successfully!');
      onSuccess(response.data);
      onClose();
      setFormData({ name: '', description: '', target_schema: { columns: [] } });
      setTargetColumns('');
    } catch (error) {
      toast.error('Failed to create template');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-xl shadow-2xl w-full max-w-lg p-6 animate-slide-up">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-2xl font-bold">Create Mapping Template</h2>
          <button onClick={onClose} className="p-2 hover:bg-gray-100 rounded-lg">
            <X className="w-5 h-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="label">Template Name *</label>
            <input
              type="text"
              className="input"
              placeholder="e.g., Customer Data Mapping"
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              required
            />
          </div>

          <div>
            <label className="label">Description</label>
            <textarea
              className="input"
              rows="2"
              placeholder="Describe this mapping template..."
              value={formData.description}
              onChange={(e) => setFormData({ ...formData, description: e.target.value })}
            />
          </div>

          <div>
            <label className="label">Target Columns *</label>
            <input
              type="text"
              className="input"
              placeholder="e.g., name, email, phone, address"
              value={targetColumns}
              onChange={(e) => setTargetColumns(e.target.value)}
              required
            />
            <p className="text-xs text-gray-500 mt-1">
              Comma-separated list of target column names
            </p>
          </div>

          <div className="flex gap-3 pt-4">
            <button type="button" onClick={onClose} className="flex-1 btn btn-secondary">
              Cancel
            </button>
            <button type="submit" disabled={loading} className="flex-1 btn btn-primary">
              {loading ? 'Creating...' : 'Create Template'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
