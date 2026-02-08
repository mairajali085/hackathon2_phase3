import axios from 'axios';

// Base API configuration
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('auth-token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle common errors
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    // Handle specific error cases
    if (error.response?.status === 401) {
      // Token expired or invalid, redirect to login
      localStorage.removeItem('auth-token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default api;

// Export individual API functions for better organization
export const authApi = {
  login: (credentials: { email: string; password: string }) =>
    api.post('/api/auth/login', credentials),

  signup: (userData: { email: string; password: string; name: string }) =>
    api.post('/api/auth/signup', userData),

  logout: () => {
    localStorage.removeItem('auth-token');
  },

  getProfile: () =>
    api.get('/api/auth/profile'),
};

export const tasksApi = {
  // Get user tasks with optional filters
  getTasks: (userId: string, filters?: { status?: string; sort?: string; order?: string }) => {
    const params = new URLSearchParams();
    if (filters?.status) params.append('status', filters.status);
    if (filters?.sort) params.append('sort', filters.sort);
    if (filters?.order) params.append('order', filters.order);

    return api.get(`/api/${userId}/tasks`, { params });
  },

  // Create a new task
  createTask: (userId: string, taskData: {
    title: string;
    description?: string;
    due_date?: string;
    priority?: 'low' | 'medium' | 'high';
    category?: string;
    status?: 'pending' | 'in-progress' | 'completed' | 'cancelled';
  }) => api.post(`/api/${userId}/tasks`, taskData),

  // Get a specific task
  getTask: (userId: string, taskId: string) =>
    api.get(`/api/${userId}/tasks/${taskId}`),

  // Update a task
  updateTask: (userId: string, taskId: string, taskData: {
    title?: string;
    description?: string;
    completed?: boolean;
    due_date?: string;
    priority?: 'low' | 'medium' | 'high';
    category?: string;
    status?: 'pending' | 'in-progress' | 'completed' | 'cancelled';
  }) => api.put(`/api/${userId}/tasks/${taskId}`, taskData),

  // Delete a task
  deleteTask: (userId: string, taskId: string) =>
    api.delete(`/api/${userId}/tasks/${taskId}`),

  // Toggle task completion
  toggleTaskCompletion: (userId: string, taskId: string, completed: boolean) =>
    api.patch(`/api/${userId}/tasks/${taskId}/complete`, { completed }),
};

export const chatApi = {
  // Send a message to the chatbot
  sendMessage: (userId: string, message: string, conversationId?: string) =>
    api.post(`/api/${userId}/chat`, {
      message,
      conversation_id: conversationId,
    }),

  // Get user conversations
  getUserConversations: (userId: string) =>
    api.get(`/api/${userId}/conversations`),

  // Get conversation history
  getConversationHistory: (userId: string, conversationId: string) =>
    api.get(`/api/${userId}/conversations/${conversationId}`),
};