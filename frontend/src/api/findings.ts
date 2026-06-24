import { apiClient } from './client';
import { Finding } from '@/types/finding';

export const listFindings = (projectId: string, params?: { skip?: number; limit?: number; severity?: string; status?: string }) =>
  apiClient.get<Finding[]>(`/projects/${projectId}/findings`, { params });

export const getFinding = (projectId: string, findingId: string) =>
  apiClient.get<Finding>(`/projects/${projectId}/findings/${findingId}`);

export const createFinding = (projectId: string, data: Partial<Finding>) =>
  apiClient.post<Finding>(`/projects/${projectId}/findings`, data);

export const updateFinding = (projectId: string, findingId: string, data: Partial<Finding>) =>
  apiClient.patch<Finding>(`/projects/${projectId}/findings/${findingId}`, data);

export const deleteFinding = (projectId: string, findingId: string) =>
  apiClient.delete(`/projects/${projectId}/findings/${findingId}`);

export const reorderFindings = (projectId: string, order: { id: string; order_index: number }[]) =>
  apiClient.post(`/projects/${projectId}/findings/reorder`, { order });
