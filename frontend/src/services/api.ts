import axios from 'axios'
import { useAuthStore } from '../stores/authStore'

const api = axios.create({
  baseURL: '/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
})

// 添加认证token
api.interceptors.request.use((config) => {
  const token = useAuthStore.getState().token
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export const authAPI = {
  login: (username: string, password: string) => 
    api.post('/auth/login', new URLSearchParams({ username, password }), {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
    }),
  
  register: (data: { email: string; username: string; password: string; full_name?: string }) =>
    api.post('/auth/register', data),
  
  getMe: () => api.get('/auth/me'),
}

export const workflowAPI = {
  list: () => api.get('/workflows'),
  
  get: (id: string) => api.get(`/workflows/${id}`),
  
  create: (data: { name: string; description?: string; graph_data: object }) =>
    api.post('/workflows', data),
  
  update: (id: string, data: { name?: string; description?: string; graph_data?: object }) =>
    api.put(`/workflows/${id}`, data),
  
  delete: (id: string) => api.delete(`/workflows/${id}`),
  
  execute: (workflowId: string, inputData?: object) =>
    api.post('/workflows/execute', { workflow_id: workflowId, input_data: inputData }),
  
  nl2workflow: (prompt: string, name?: string) =>
    api.post('/workflows/nl2workflow', { prompt, name }),
  
  listTemplates: () => api.get('/workflows/templates'),
}

export default api
