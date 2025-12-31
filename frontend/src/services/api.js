import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Notes API
export const notesAPI = {
  create: (note) => api.post('/api/notes/', note),
  getAll: (skip = 0, limit = 100) => api.get(`/api/notes/?skip=${skip}&limit=${limit}`),
  getById: (id) => api.get(`/api/notes/${id}`),
  search: (query) => api.post('/api/notes/search', query),
  query: (userQuery, filters = {}) => api.post('/api/notes/query', null, {
    params: { user_query: userQuery, ...filters }
  }),
  askAboutNote: (noteId, question) => api.post(`/api/notes/${noteId}/ask`, null, {
    params: { question }
  }),
  delete: (id) => api.delete(`/api/notes/${id}`),
};

// Todos API
export const todosAPI = {
  create: (todo) => api.post('/api/todos/', todo),
  getAll: (taskDate = null) => {
    const params = taskDate ? { task_date: taskDate } : {};
    return api.get('/api/todos/', { params });
  },
  getPending: (taskDate = null) => {
    const params = taskDate ? { task_date: taskDate } : {};
    return api.get('/api/todos/pending', { params });
  },
  getById: (id) => api.get(`/api/todos/${id}`),
  update: (id, todo) => api.put(`/api/todos/${id}`, todo),
  query: (userQuery) => api.post('/api/todos/query', null, {
    params: { user_query: userQuery }
  }),
  delete: (id) => api.delete(`/api/todos/${id}`),
};

// Voice API
export const voiceAPI = {
  stt: (audioFile, useWhisper = true) => {
    const formData = new FormData();
    formData.append('audio', audioFile);
    return api.post('/api/voice/stt', formData, {
      params: { use_whisper: useWhisper },
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  tts: (text, useOpenAI = true) => {
    return api.post('/api/voice/tts', null, {
      params: { text, use_openai: useOpenAI },
      responseType: 'blob',
    });
  },
  query: (audioFile, module = 'memory', useWhisper = true) => {
    const formData = new FormData();
    formData.append('audio', audioFile);
    return api.post('/api/voice/query', formData, {
      params: { module, use_whisper: useWhisper },
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
};

export default api;

