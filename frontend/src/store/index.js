/**
 * Global State Management with Zustand
 */
import { create } from 'zustand';
import { authAPI } from '../services/api';

// Auth Store
export const useAuthStore = create((set) => ({
  user: null,
  isAuthenticated: false,
  isLoading: false,
  error: null,

  login: async (credentials) => {
    set({ isLoading: true, error: null });
    try {
      const response = await authAPI.login(credentials);
      const { user, tokens } = response.data;
      
      localStorage.setItem('access_token', tokens.access);
      localStorage.setItem('refresh_token', tokens.refresh);
      
      set({ user, isAuthenticated: true, isLoading: false });
      return { success: true };
    } catch (error) {
      set({ error: error.response?.data?.error || 'Login failed', isLoading: false });
      return { success: false, error: error.response?.data?.error };
    }
  },

  register: async (userData) => {
    set({ isLoading: true, error: null });
    try {
      const response = await authAPI.register(userData);
      const { user, tokens } = response.data;
      
      localStorage.setItem('access_token', tokens.access);
      localStorage.setItem('refresh_token', tokens.refresh);
      
      set({ user, isAuthenticated: true, isLoading: false });
      return { success: true };
    } catch (error) {
      set({ error: error.response?.data || 'Registration failed', isLoading: false });
      return { success: false, error: error.response?.data };
    }
  },

  logout: async () => {
    try {
      const refreshToken = localStorage.getItem('refresh_token');
      if (refreshToken) {
        await authAPI.logout(refreshToken);
      }
    } catch (error) {
      console.error('Logout error:', error);
    } finally {
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      set({ user: null, isAuthenticated: false });
    }
  },

  setUser: (user) => set({ user, isAuthenticated: true }),
  
  checkAuth: () => {
    const token = localStorage.getItem('access_token');
    if (token) {
      set({ isAuthenticated: true });
    }
  },
}));

// Files Store
export const useFilesStore = create((set, get) => ({
  files: [],
  currentFile: null,
  isLoading: false,
  error: null,

  setFiles: (files) => set({ files }),
  setCurrentFile: (file) => set({ currentFile: file }),
  
  addFile: (file) => set((state) => ({ files: [file, ...state.files] })),
  
  updateFile: (fileId, updates) => set((state) => ({
    files: state.files.map(f => f.id === fileId ? { ...f, ...updates } : f),
    currentFile: state.currentFile?.id === fileId ? { ...state.currentFile, ...updates } : state.currentFile,
  })),
  
  removeFile: (fileId) => set((state) => ({
    files: state.files.filter(f => f.id !== fileId),
    currentFile: state.currentFile?.id === fileId ? null : state.currentFile,
  })),

  setLoading: (isLoading) => set({ isLoading }),
  setError: (error) => set({ error }),
}));

// Validation Store
export const useValidationStore = create((set, get) => ({
  schemas: [],
  results: [],
  currentSchema: null,
  currentResult: null,
  isLoading: false,
  error: null,

  setSchemas: (schemas) => set({ schemas }),
  setResults: (results) => set({ results }),
  setCurrentSchema: (schema) => set({ currentSchema: schema }),
  setCurrentResult: (result) => set({ currentResult: result }),
  
  addSchema: (schema) => set((state) => ({ schemas: [schema, ...state.schemas] })),
  
  updateSchema: (schemaId, updates) => set((state) => ({
    schemas: state.schemas.map(s => s.id === schemaId ? { ...s, ...updates } : s),
    currentSchema: state.currentSchema?.id === schemaId ? { ...state.currentSchema, ...updates } : state.currentSchema,
  })),
  
  removeSchema: (schemaId) => set((state) => ({
    schemas: state.schemas.filter(s => s.id !== schemaId),
    currentSchema: state.currentSchema?.id === schemaId ? null : state.currentSchema,
  })),

  addResult: (result) => set((state) => ({ results: [result, ...state.results] })),
  
  updateResult: (resultId, updates) => set((state) => ({
    results: state.results.map(r => r.id === resultId ? { ...r, ...updates } : r),
    currentResult: state.currentResult?.id === resultId ? { ...state.currentResult, ...updates } : state.currentResult,
  })),

  setLoading: (isLoading) => set({ isLoading }),
  setError: (error) => set({ error }),
}));

// Mapping Store
export const useMappingStore = create((set, get) => ({
  templates: [],
  transformations: [],
  currentTemplate: null,
  isLoading: false,
  error: null,

  setTemplates: (templates) => set({ templates }),
  setTransformations: (transformations) => set({ transformations }),
  setCurrentTemplate: (template) => set({ currentTemplate: template }),
  
  addTemplate: (template) => set((state) => ({ templates: [template, ...state.templates] })),
  
  updateTemplate: (templateId, updates) => set((state) => ({
    templates: state.templates.map(t => t.id === templateId ? { ...t, ...updates } : t),
    currentTemplate: state.currentTemplate?.id === templateId ? { ...state.currentTemplate, ...updates } : state.currentTemplate,
  })),
  
  removeTemplate: (templateId) => set((state) => ({
    templates: state.templates.filter(t => t.id !== templateId),
    currentTemplate: state.currentTemplate?.id === templateId ? null : state.currentTemplate,
  })),

  setLoading: (isLoading) => set({ isLoading }),
  setError: (error) => set({ error }),
}));
