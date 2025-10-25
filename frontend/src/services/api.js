import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export const celebrityAPI = {
  getAll: () => api.get('/celebrities'),
  getById: (id) => api.get(`/celebrities/${id}`),
  create: (data) => api.post('/celebrities', data),
  delete: (id) => api.delete(`/celebrities/${id}`),
}

export const postsAPI = {
  getByCelebrity: (celebrityId, params) => 
    api.get(`/posts/${celebrityId}`, { params }),
  getStats: (celebrityId) => 
    api.get(`/posts/${celebrityId}/stats`),
  collect: (celebrityId) => 
    api.post(`/posts/${celebrityId}/collect`),
}

export const analysisAPI = {
  create: (data) => api.post('/analysis', data),
  getByCelebrity: (celebrityId, type) => 
    api.get(`/analysis/${celebrityId}`, { params: { analysis_type: type } }),
  getResult: (analysisId) => 
    api.get(`/analysis/result/${analysisId}`),
}

export const timelineAPI = {
  get: (celebrityId, params) => 
    api.get(`/timeline/${celebrityId}`, { params }),
  getCorrelations: (celebrityId, daysWindow) => 
    api.get(`/timeline/${celebrityId}/correlations`, { params: { days_window: daysWindow } }),
}

export default api
