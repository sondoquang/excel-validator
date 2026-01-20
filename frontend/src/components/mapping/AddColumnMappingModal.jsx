import React, { useState } from 'react';
import { X } from 'lucide-react';
import { mappingAPI } from '../../services/api';
import toast from 'react-hot-toast';

const TRANSFORMATIONS = [
  { value: '', label: 'None' },
  { value: 'trim', label: 'Trim whitespace' },
  { value: 'uppercase', label: 'Convert to UPPERCASE' },
  { value: 'lowercase', label: 'Convert to lowercase' },
  { value: 'title_case', label: 'Convert to Title Case' },
  { value: 'date_format', label: 'Format date' },
  { value: 'replace', label: 'Replace text' },
  { value: 'concat', label: 'Concatenate values' },
];

export default function AddColumnMappingModal({ isOpen, onClose, templateId, onSuccess }) {
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    source_column: '',
    target_column: '',
    transformation: null,
    default_value: '',
  });

  const [transformType, setTransformType] = useState('');
  const [transformParams, setTransformParams] = useState({});

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const payload = {
        ...formData,
        transformation: transformType ? {
          type: transformType,
          ...transformParams
        } : null
      };

      await mappingAPI.templates.addMapping(templateId, payload);
      toast.success('Mapping added successfully!');
      onSuccess();
      onClose();
      resetForm();
    } catch (error) {
      toast.error('Failed to add mapping');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const resetForm = () => {
    setFormData({
      source_column: '',
      target_column: '',
      transformation: null,
      default_value: '',
    });
    setTransformType('');
    setTransformParams({});
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-xl shadow-2xl w-full max-w-lg p-6 animate-slide-up max-h-[90vh] overflow-y-auto">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-2xl font-bold">Add Column Mapping</h2>
          <button onClick={onClose} className="p-2 hover:bg-gray-100 rounded-lg">
            <X className="w-5 h-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="label">Source Column *</label>
            <input
              type="text"
              className="input"
              placeholder="Column name from source file"
              value={formData.source_column}
              onChange={(e) => setFormData({ ...formData, source_column: e.target.value })}
              required
            />
          </div>

          <div>
            <label className="label">Target Column *</label>
            <input
              type="text"
              className="input"
              placeholder="Column name in target schema"
              value={formData.target_column}
              onChange={(e) => setFormData({ ...formData, target_column: e.target.value })}
              required
            />
          </div>

          <div>
            <label className="label">Transformation (Optional)</label>
            <select
              className="input"
              value={transformType}
              onChange={(e) => {
                setTransformType(e.target.value);
                setTransformParams({});
              }}
            >
              {TRANSFORMATIONS.map(t => (
                <option key={t.value} value={t.value}>{t.label}</option>
              ))}
            </select>
          </div>

          {/* Transformation Parameters */}
          {transformType === 'date_format' && (
            <div>
              <label className="label">Date Format</label>
              <input
                type="text"
                className="input"
                placeholder="e.g., %Y-%m-%d"
                value={transformParams.format || ''}
                onChange={(e) => setTransformParams({ ...transformParams, format: e.target.value })}
              />
            </div>
          )}

          {transformType === 'replace' && (
            <>
              <div>
                <label className="label">Find Text</label>
                <input
                  type="text"
                  className="input"
                  placeholder="Text to find"
                  value={transformParams.find || ''}
                  onChange={(e) => setTransformParams({ ...transformParams, find: e.target.value })}
                />
              </div>
              <div>
                <label className="label">Replace With</label>
                <input
                  type="text"
                  className="input"
                  placeholder="Replacement text"
                  value={transformParams.replace || ''}
                  onChange={(e) => setTransformParams({ ...transformParams, replace: e.target.value })}
                />
              </div>
            </>
          )}

          {transformType === 'concat' && (
            <div>
              <label className="label">Separator</label>
              <input
                type="text"
                className="input"
                placeholder="e.g., space, comma, hyphen"
                value={transformParams.separator || ' '}
                onChange={(e) => setTransformParams({ ...transformParams, separator: e.target.value })}
              />
            </div>
          )}

          <div>
            <label className="label">Default Value (Optional)</label>
            <input
              type="text"
              className="input"
              placeholder="Value to use if source is empty"
              value={formData.default_value}
              onChange={(e) => setFormData({ ...formData, default_value: e.target.value })}
            />
          </div>

          <div className="flex gap-3 pt-4">
            <button type="button" onClick={onClose} className="flex-1 btn btn-secondary">
              Cancel
            </button>
            <button type="submit" disabled={loading} className="flex-1 btn btn-primary">
              {loading ? 'Adding...' : 'Add Mapping'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
