import React, { useEffect } from 'react';
import { validationAPI } from '../../services/api';
import { useValidationStore } from '../../store';

export default function Results() {
  const { results, setResults } = useValidationStore();

  useEffect(() => {
    loadResults();
  }, []);

  const loadResults = async () => {
    try {
      const response = await validationAPI.results.list();
      setResults(response.data.results);
    } catch (error) {
      console.error('Failed to load results');
    }
  };

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">Validation Results</h1>
      
      <div className="card">
        <table className="min-w-full">
          <thead>
            <tr className="border-b">
              <th className="text-left py-3 px-4">File</th>
              <th className="text-left py-3 px-4">Schema</th>
              <th className="text-left py-3 px-4">Status</th>
              <th className="text-left py-3 px-4">Valid Rows</th>
              <th className="text-left py-3 px-4">Invalid Rows</th>
            </tr>
          </thead>
          <tbody>
            {results.map((result) => (
              <tr key={result.id} className="border-b hover:bg-gray-50">
                <td className="py-3 px-4">{result.file_name}</td>
                <td className="py-3 px-4">{result.schema_name}</td>
                <td className="py-3 px-4">
                  <span className={`px-2 py-1 rounded-full text-sm ${
                    result.status === 'completed' ? 'bg-success-100 text-success-700' :
                    'bg-primary-100 text-primary-700'
                  }`}>
                    {result.status}
                  </span>
                </td>
                <td className="py-3 px-4">{result.valid_rows}</td>
                <td className="py-3 px-4">{result.invalid_rows}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
