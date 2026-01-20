/**
 * API Service Layer
 * Centralized API communication
 */
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor to handle token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const refreshToken = localStorage.getItem('refresh_token');
        const response = await axios.post(`${API_BASE_URL}/auth/refresh/`, {
          refresh: refreshToken,
        });

        const { access } = response.data;
        localStorage.setItem('access_token', access);

        originalRequest.headers.Authorization = `Bearer ${access}`;
        return api(originalRequest);
      } catch (refreshError) {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  login: (credentials) => api.post('/auth/login/', credentials),
  register: (userData) => api.post('/auth/register/', userData),
  logout: (refreshToken) => api.post('/auth/logout/', { refresh: refreshToken }),
};

// Files API
export const filesAPI = {
  upload: (formData) => {
    return api.post('/files/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  list: (params) => api.get('/files/', { params }),
  get: (id) => api.get(`/files/${id}/`),
  delete: (id) => api.delete(`/files/${id}/delete_file/`),
  analyze: (id) => api.get(`/files/${id}/analyze/`),
  preview: (id, rows = 20) => api.get(`/files/${id}/preview/`, { params: { rows } }),
  logs: (id) => api.get(`/files/${id}/logs/`),
  createVersion: (id, description) => api.post(`/files/${id}/create_version/`, { description }),
  versions: (id) => api.get(`/files/${id}/versions/`),
};

// Validation API
export const validationAPI = {
  schemas: {
    list: (params) => api.get('/validation/schemas/', { params }),
    create: (data) => api.post('/validation/schemas/', data),
    get: (id) => api.get(`/validation/schemas/${id}/`),
    update: (id, data) => api.put(`/validation/schemas/${id}/`, data),
    delete: (id) => api.delete(`/validation/schemas/${id}/`),
    duplicate: (id) => api.post(`/validation/schemas/${id}/duplicate/`),
    addRule: (id, rule) => api.post(`/validation/schemas/${id}/add_rule/`, rule),
    rules: (id) => api.get(`/validation/schemas/${id}/rules/`),
  },
  results: {
    list: (params) => api.get('/validation/results/', { params }),
    get: (id) => api.get(`/validation/results/${id}/`),
    run: (fileId, schemaId) => api.post('/validation/results/run_validation/', {
      file_id: fileId,
      schema_id: schemaId,
    }),
    errors: (id, page = 1, pageSize = 50) => api.get(`/validation/results/${id}/errors/`, {
      params: { page, page_size: pageSize },
    }),
    exportErrors: (id, format = 'xlsx') => api.post(`/validation/results/${id}/export_errors/`, { format }),
  },
  duplicates: {
    list: (params) => api.get('/validation/duplicates/', { params }),
    check: (fileId, columns, checkType = 'single_file') => api.post('/validation/duplicates/check_duplicates/', {
      file_id: fileId,
      columns,
      check_type: checkType,
    }),
    get: (id) => api.get(`/validation/duplicates/${id}/`),
    groups: (id, page = 1, pageSize = 20) => api.get(`/validation/duplicates/${id}/groups/`, {
      params: { page, page_size: pageSize },
    }),
  },
};

// Mapping API
export const mappingAPI = {
  templates: {
    list: (params) => api.get('/mapping/templates/', { params }),
    create: (data) => api.post('/mapping/templates/', data),
    get: (id) => api.get(`/mapping/templates/${id}/`),
    update: (id, data) => api.put(`/mapping/templates/${id}/`, data),
    delete: (id) => api.delete(`/mapping/templates/${id}/`),
    duplicate: (id) => api.post(`/mapping/templates/${id}/duplicate/`),
    addMapping: (id, mapping) => api.post(`/mapping/templates/${id}/add_mapping/`, mapping),
    updateMapping: (id, mappingData) => api.put(`/mapping/templates/${id}/update_mapping/`, mappingData),
    deleteMapping: (id, mappingId) => api.delete(`/mapping/templates/${id}/delete_mapping/`, {
      params: { mapping_id: mappingId },
    }),
    mappings: (id) => api.get(`/mapping/templates/${id}/mappings/`),
    apply: (id, fileId) => api.post(`/mapping/templates/${id}/apply_template/`, { file_id: fileId }),
  },
  transformations: {
    list: (params) => api.get('/mapping/transformations/', { params }),
    get: (id) => api.get(`/mapping/transformations/${id}/`),
    errors: (id, page = 1, pageSize = 50) => api.get(`/mapping/transformations/${id}/errors/`, {
      params: { page, page_size: pageSize },
    }),
  },
};

export default api;
