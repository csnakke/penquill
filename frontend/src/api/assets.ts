import { apiClient } from './client';

export interface Asset {
  id: string;
  filename: string;
  path: string;
  mime_type: string;
  size_bytes: number;
  url: string;
  finding_id: string | null;
  project_id: string | null;
  caption: string | null;
  created_at: string;
}

export const uploadAsset = (file: File, opts?: { findingId?: string; projectId?: string; caption?: string }) => {
  const formData = new FormData();
  formData.append('file', file);
  const params: Record<string, string> = {};
  if (opts?.findingId) params.finding_id = opts.findingId;
  if (opts?.projectId) params.project_id = opts.projectId;
  if (opts?.caption) params.caption = opts.caption;
  return apiClient.post<Asset>('/assets/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    params,
  });
};

export const getAsset = (id: string) =>
  apiClient.get<Asset>(`/assets/${id}`);
