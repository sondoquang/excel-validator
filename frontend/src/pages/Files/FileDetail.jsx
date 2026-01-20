import React, { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { filesAPI } from '../../services/api';
import toast from 'react-hot-toast';

export default function FileDetail() {
  const { id } = useParams();
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);

  useEffect(() => {
    loadFile();
  }, [id]);

  const loadFile = async () => {
    try {
      const fileRes = await filesAPI.get(id);
      const previewRes = await filesAPI.preview(id, 2000);
      setFile(fileRes.data);
      setPreview(previewRes.data);
    } catch (error) {
      toast.error('Failed to load file');
    }
  };

  if (!file) return <div>Loading...</div>;

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">{file.original_filename}</h1>
      
      <div className="card">
        <h2 className="text-xl font-semibold mb-4">File Information</h2>
        <dl className="grid grid-cols-2 gap-4">
          <div>
            <dt className="text-sm text-gray-600">Total Rows</dt>
            <dd className="text-lg font-semibold">{file.total_rows}</dd>
          </div>
          <div>
            <dt className="text-sm text-gray-600">Total Columns</dt>
            <dd className="text-lg font-semibold">{file.total_columns}</dd>
          </div>
        </dl>
      </div>

      {preview && (
        <div className="card overflow-x-auto">
          <h2 className="text-xl font-semibold mb-4">Data Preview</h2>
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                {preview.columns.map((col) => (
                  <th key={col} className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    {col}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {preview.data.map((row, idx) => (
                <tr key={idx}>
                  {preview.columns.map((col) => (
                    <td key={col} className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {row[col]}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
