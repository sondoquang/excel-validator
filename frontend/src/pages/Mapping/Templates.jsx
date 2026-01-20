import React, { useEffect } from 'react';
import { mappingAPI } from '../../services/api';
import { useMappingStore } from '../../store';
import { Plus } from 'lucide-react';

export default function Templates() {
  const { templates, setTemplates } = useMappingStore();

  useEffect(() => {
    loadTemplates();
  }, []);

  const loadTemplates = async () => {
    try {
      const response = await mappingAPI.templates.list();
      setTemplates(response.data.results);
    } catch (error) {
      console.error('Failed to load templates');
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold">Mapping Templates</h1>
        <button className="btn btn-primary">
          <Plus className="w-5 h-5 mr-2" />
          Create Template
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {templates.map((template) => (
          <div key={template.id} className="card">
            <h3 className="font-semibold text-lg mb-2">{template.name}</h3>
            <p className="text-sm text-gray-600 mb-4">{template.description}</p>
            <div className="flex justify-between items-center">
              <span className="text-sm text-gray-500">{template.mappings_count} mappings</span>
              <button className="btn btn-secondary btn-sm">Edit</button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
