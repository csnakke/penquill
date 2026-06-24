import { apiClient } from './client';

export const login = (username: string, password: string) =>
  apiClient.post('/auth/login', { username, password });

export const getMe = () => apiClient.get('/auth/me');

export const logout = () => apiClient.post('/auth/logout');
