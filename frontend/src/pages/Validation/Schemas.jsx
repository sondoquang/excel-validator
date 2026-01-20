import React, { useEffect } from 'react';
import { validationAPI } from '../../services/api';
import { useValidationStore } from '../../store';
import { Plus } from 'lucide-react';

export default function Schemas() {
  const { schemas, setSchemas } = useValidationStore();

  useEffect(() => {
    loadSchemas();
  }, []);

  const loadSchemas = async () => {
    try {
      const response = await validationAPI.schemas.list();
      setSchemas(response.data.results);
    } catch (error) {
      console.error('Failed to load schemas');
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold">Validation Schemas</h1>
        <button className="btn btn-primary">
          <Plus className="w-5 h-5 mr-2" />
          Create Schema
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {schemas.map((schema) => (
          <div key={schema.id} className="card">
            <h3 className="font-semibold text-lg mb-2">{schema.name}</h3>
            <p className="text-sm text-gray-600 mb-4">{schema.description}</p>
            <div className="flex justify-between items-center">
              <span className="text-sm text-gray-500">{schema.rules_count} rules</span>
              <button className="btn btn-secondary btn-sm">Edit</button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
