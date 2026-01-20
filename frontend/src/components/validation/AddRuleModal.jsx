import React, { useState } from 'react';
import { X } from 'lucide-react';
import { validationAPI } from '../../services/api';
import toast from 'react-hot-toast';

const RULE_TYPES = [
  { value: 'required', label: 'Required', params: [] },
  { value: 'unique', label: 'Unique', params: [] },
  { value: 'data_type', label: 'Data Type', params: ['type'] },
  { value: 'range', label: 'Range', params: ['min', 'max'] },
  { value: 'regex', label: 'Regex Pattern', params: ['pattern'] },
  { value: 'length', label: 'Length', params: ['min_length', 'max_length'] },
  { value: 'date_format', label: 'Date Format', params: ['format'] },
  { value: 'email', label: 'Email', params: [] },
];

const DATA_TYPES = ['string', 'integer', 'float', 'date', 'datetime', 'boolean'];

export default function AddRuleModal({ isOpen, onClose, schemaId, onSuccess }) {
  const [loading, setLoading] = useState(false);
  const [formData, setFormData] = useState({
    column_name: '',
    rule_type: 'required',
    parameters: {},
    error_message: '',
  });

  const selectedRule = RULE_TYPES.find(r => r.value === formData.rule_type);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      await validationAPI.schemas.addRule(schemaId, formData);
      toast.success('Rule added successfully!');
      onSuccess();
      onClose();
      setFormData({
        column_name: '',
        rule_type: 'required',
        parameters: {},
        error_message: '',
      });
    } catch (error) {
      toast.error('Failed to add rule');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const updateParameter = (key, value) => {
    setFormData({
      ...formData,
      parameters: { ...formData.parameters, [key]: value }
    });
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-xl shadow-2xl w-full max-w-lg p-6 animate-slide-up max-h-[90vh] overflow-y-auto">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-2xl font-bold">Add Validation Rule</h2>
          <button onClick={onClose} className="p-2 hover:bg-gray-100 rounded-lg">
            <X className="w-5 h-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          {/* Column Name */}
          <div>
            <label className="label">Column Name *</label>
            <input
              type="text"
              className="input"
              placeholder="e.g., email, age, phone"
              value={formData.column_name}
              onChange={(e) => setFormData({ ...formData, column_name: e.target.value })}
              required
            />
          </div>

          {/* Rule Type */}
          <div>
            <label className="label">Rule Type *</label>
            <select
              className="input"
              value={formData.rule_type}
              onChange={(e) => setFormData({ ...formData, rule_type: e.target.value, parameters: {} })}
            >
              {RULE_TYPES.map(rule => (
                <option key={rule.value} value={rule.value}>
                  {rule.label}
                </option>
              ))}
            </select>
          </div>

          {/* Dynamic Parameters */}
          {selectedRule?.params.includes('type') && (
            <div>
              <label className="label">Data Type *</label>
              <select
                className="input"
                value={formData.parameters.type || ''}
                onChange={(e) => updateParameter('type', e.target.value)}
                required
              >
                <option value="">Select type...</option>
                {DATA_TYPES.map(type => (
                  <option key={type} value={type}>{type}</option>
                ))}
              </select>
            </div>
          )}

          {selectedRule?.params.includes('min') && (
            <div>
              <label className="label">Minimum Value</label>
              <input
                type="number"
                className="input"
                placeholder="0"
                value={formData.parameters.min || ''}
                onChange={(e) => updateParameter('min', parseFloat(e.target.value))}
              />
            </div>
          )}

          {selectedRule?.params.includes('max') && (
            <div>
              <label className="label">Maximum Value</label>
              <input
                type="number"
                className="input"
                placeholder="100"
                value={formData.parameters.max || ''}
                onChange={(e) => updateParameter('max', parseFloat(e.target.value))}
              />
            </div>
          )}

          {selectedRule?.params.includes('pattern') && (
            <div>
              <label className="label">Regex Pattern *</label>
              <input
                type="text"
                className="input"
                placeholder="e.g., ^[A-Z]{3}-\d{4}$"
                value={formData.parameters.pattern || ''}
                onChange={(e) => updateParameter('pattern', e.target.value)}
                required
              />
            </div>
          )}

          {selectedRule?.params.includes('min_length') && (
            <div>
              <label className="label">Minimum Length</label>
              <input
                type="number"
                className="input"
                placeholder="0"
                value={formData.parameters.min_length || ''}
                onChange={(e) => updateParameter('min_length', parseInt(e.target.value))}
              />
            </div>
          )}

          {selectedRule?.params.includes('max_length') && (
            <div>
              <label className="label">Maximum Length</label>
              <input
                type="number"
                className="input"
                placeholder="255"
                value={formData.parameters.max_length || ''}
                onChange={(e) => updateParameter('max_length', parseInt(e.target.value))}
              />
            </div>
          )}

          {selectedRule?.params.includes('format') && (
            <div>
              <label className="label">Date Format *</label>
              <input
                type="text"
                className="input"
                placeholder="e.g., %Y-%m-%d or %d/%m/%Y"
                value={formData.parameters.format || ''}
                onChange={(e) => updateParameter('format', e.target.value)}
                required
              />
              <p className="text-xs text-gray-500 mt-1">
                Examples: %Y-%m-%d (2024-01-20), %d/%m/%Y (20/01/2024)
              </p>
            </div>
          )}

          {/* Error Message */}
          <div>
            <label className="label">Custom Error Message</label>
            <input
              type="text"
              className="input"
              placeholder="Optional custom error message"
              value={formData.error_message}
              onChange={(e) => setFormData({ ...formData, error_message: e.target.value })}
            />
          </div>

          {/* Actions */}
          <div className="flex gap-3 pt-4">
            <button type="button" onClick={onClose} className="flex-1 btn btn-secondary">
              Cancel
            </button>
            <button type="submit" disabled={loading} className="flex-1 btn btn-primary">
              {loading ? 'Adding...' : 'Add Rule'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
