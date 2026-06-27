import axios from 'axios';

// Vite exposes environment variables prefixed with VITE_ on import.meta.env
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

/**
 * Configure global Axios instance for backend communications.
 * Includes defaults for Content-Type and standardized timeouts.
 */
export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'application/json',
  },
  timeout: 10000, // 10s timeout
});

// Request interceptor to automatically inject the Bearer JWT token from localStorage
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);


// Interceptor for centralized API logging and error reporting
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API client error handshake:', {
      url: error.config?.url,
      method: error.config?.method,
      status: error.response?.status,
      message: error.message,
    });
    return Promise.reject(error);
  }
);
