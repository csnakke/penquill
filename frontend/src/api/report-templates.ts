import { apiClient } from './client';
import { ReportTemplate } from '@/types/template';

export const listReportTemplates = (params?: { skip?: number; limit?: number; format?: string }) =>
  apiClient.get<ReportTemplate[]>('/report-templates', { params });

export const getReportTemplate = (id: string) =>
  apiClient.get<ReportTemplate>(`/report-templates/${id}`);

export const uploadReportTemplate = (file: File, onUploadProgress?: (progress: number) => void) => {
  const formData = new FormData();
  formData.append('file', file);
  return apiClient.post<ReportTemplate>('/report-templates/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress: (progressEvent) => {
      if (onUploadProgress && progressEvent.total) {
        onUploadProgress(Math.round((progressEvent.loaded * 100) / progressEvent.total));
      }
    },
  });
};

export const deleteReportTemplate = (id: string) =>
  apiClient.delete(`/report-templates/${id}`);

export const activateReportTemplate = (id: string) =>
  apiClient.post(`/report-templates/${id}/activate`);

export const downloadTemplateFile = (id: string) =>
  apiClient.get(`/report-templates/${id}/download-template`, { responseType: 'blob' });

export const downloadReferenceTemplate = () =>
  apiClient.get('/report-templates/reference-download', { responseType: 'blob' });

export const downloadPdfStarter = () =>
  apiClient.get('/report-templates/pdf-starter-download', { responseType: 'blob' });
