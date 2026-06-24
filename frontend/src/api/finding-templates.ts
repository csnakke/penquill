import { apiClient } from './client';
import { FindingTemplate } from '@/types/finding';

export const listFindingTemplates = (params?: { skip?: number; limit?: number; severity?: string; tags?: string }) =>
  apiClient.get<FindingTemplate[]>('/finding-templates', { params });

export const getFindingTemplate = (id: string) =>
  apiClient.get<FindingTemplate>(`/finding-templates/${id}`);

export const createFindingTemplate = (data: Partial<FindingTemplate>) =>
  apiClient.post<FindingTemplate>('/finding-templates', data);

export const updateFindingTemplate = (id: string, data: Partial<FindingTemplate>) =>
  apiClient.patch<FindingTemplate>(`/finding-templates/${id}`, data);

export const deleteFindingTemplate = (id: string) =>
  apiClient.delete(`/finding-templates/${id}`);

export const applyTemplateToProject = (templateId: string, projectId: string) =>
  apiClient.post(`/finding-templates/${templateId}/apply`, { project_id: projectId });

export const exportFindingTemplates = () =>
  apiClient.get('/finding-templates/export', { responseType: 'blob' });

export const importFindingTemplates = (file: File) => {
  const form = new FormData();
  form.append('file', file);
  return apiClient.post<{ created: number; skipped: number; total: number }>(
    '/finding-templates/import',
    form,
    { headers: { 'Content-Type': 'multipart/form-data' } },
  );
};
