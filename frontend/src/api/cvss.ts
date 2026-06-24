import { apiClient } from './client';

export interface CVSSCalculateRequest {
  vector: string;
}

export interface CVSSCalculateResponse {
  score: number;
  severity: string;
  vector: string;
}

export const calculateCVSS = (vector: string) =>
  apiClient.post<CVSSCalculateResponse>('/cvss/calculate', { vector });
