import { apiClient } from './client';
import { Project, Branding } from '@/types/project';

export const listProjects = (params?: { skip?: number; limit?: number; status?: string }) =>
  apiClient.get<Project[]>('/projects', { params });

export const getProject = (id: string) =>
  apiClient.get<Project>(`/projects/${id}`);

export const createProject = (data: Partial<Project>) =>
  apiClient.post<Project>('/projects', data);

export const updateProject = (id: string, data: Partial<Project>) =>
  apiClient.patch<Project>(`/projects/${id}`, data);

export const deleteProject = (id: string) =>
  apiClient.delete(`/projects/${id}`);

export const getProjectFindings = (projectId: string, params?: { skip?: number; limit?: number }) =>
  apiClient.get(`/projects/${projectId}/findings`, { params });

export const reorderFindings = (projectId: string, order: { id: string; order_index: number }[]) =>
  apiClient.post(`/projects/${projectId}/findings/reorder`, { order });

export const getBranding = (projectId: string) =>
  apiClient.get<Branding>(`/projects/${projectId}/branding`);

export const updateBranding = (projectId: string, data: Partial<Branding>) =>
  apiClient.patch<Branding>(`/projects/${projectId}/branding`, data);

export const exportProject = (projectId: string, format: 'docx' | 'pdf', templateId?: string) =>
  apiClient.post(
    `/projects/${projectId}/export`,
    { format, template_id: templateId },
    { responseType: 'blob' }
  );

export const getExportLogs = (projectId: string) =>
  apiClient.get(`/projects/${projectId}/export-logs`);
