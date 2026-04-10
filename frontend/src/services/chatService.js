import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const chatService = {
  getConversations: async () => {
    const response = await api.get('/api/conversations');
    return response.data;
  },

  createConversation: async () => {
    const response = await api.post('/api/conversations');
    return response.data;
  },

  getConversation: async (conversationId) => {
    const response = await api.get(`/api/conversations/${conversationId}`);
    return response.data;
  },

  updateConversation: async (conversationId, data) => {
    const response = await api.put(`/api/conversations/${conversationId}`, data);
    return response.data;
  },

  deleteConversation: async (conversationId) => {
    await api.delete(`/api/conversations/${conversationId}`);
  },

  getMessages: async (conversationId) => {
    const response = await api.get(`/api/conversations/${conversationId}/messages`);
    return response.data;
  },

  sendMessage: async (conversationId, content) => {
    const response = await api.post('/api/chat', {
      conversation_id: conversationId,
      message: content,
    });
    return response.data;
  },

  getQuickSuggestions: async () => {
    const response = await api.get('/api/suggestions');
    return response.data;
  },

  submitFeedback: async (messageId, feedback) => {
    const response = await api.post(`/api/messages/${messageId}/feedback`, feedback);
    return response.data;
  },

  analyzeLog: async (logContent) => {
    const response = await api.post('/api/analyze-log', { log: logContent });
    return response.data;
  },

  getCommandSuggestions: async (query) => {
    const response = await api.get(`/api/commands/suggest?q=${encodeURIComponent(query)}`);
    return response.data;
  },
};
