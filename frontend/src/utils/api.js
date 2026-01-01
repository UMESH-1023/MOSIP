import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000, // 30 seconds timeout
});

// Request interceptor to add auth headers if needed
api.interceptors.request.use(
  (config) => {
    // Add any auth headers here if needed
    // config.headers.Authorization = `Bearer ${localStorage.getItem('token')}`;
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle errors globally
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    console.error('API Error:', error);
    return Promise.reject(error);
  }
);

export const ocrAPI = {
  // Upload and process document
  processDocument: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    
    return api.post('/ocr/process', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      onUploadProgress: (progressEvent) => {
        const progress = Math.round((progressEvent.loaded * 100) / progressEvent.total);
        // You can handle progress updates here
        console.log(`Upload progress: ${progress}%`);
      },
    });
  },

  // Get processing status
  getProcessingStatus: (documentId) => {
    return api.get(`/ocr/status/${documentId}`);
  },

  // Get OCR results
  getOCRResult: (documentId) => {
    return api.get(`/ocr/result/${documentId}`);
  },

  // Validate document with manual corrections
  validateDocument: (documentId, manualCorrections = {}) => {
    return api.post('/ocr/validate', {
      document_id: documentId,
      manual_corrections: manualCorrections
    });
  },

  // Search documents
  searchDocuments: (filters = {}) => {
    return api.get('/ocr/search', { params: filters });
  },

  // Health check
  healthCheck: () => {
    return api.get('/health');
  }
};

export default api;