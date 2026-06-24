import { apiClient } from './client';

export interface AIRequest {
  content: string;
  instruction?: string;
  field?: string;
  finding_id?: string;
  project_id?: string;
}

export interface AIResponse {
  result: string;
}

// Generic AI generation (non-streaming)
export const aiGenerate = (data: AIRequest) =>
  apiClient.post<AIResponse>('/ai/generate', data);

export const aiImproveWriting = (data: AIRequest) =>
  apiClient.post<AIResponse>('/ai/improve-writing', data);

export const aiSuggestImpact = (data: AIRequest) =>
  apiClient.post<AIResponse>('/ai/suggest-impact', data);

export const aiSuggestRemediation = (data: AIRequest) =>
  apiClient.post<AIResponse>('/ai/suggest-remediation', data);

export const aiSuggestDescription = (data: AIRequest) =>
  apiClient.post<AIResponse>('/ai/suggest-description', data);

// Streaming AI call — returns a ReadableStream
export const aiGenerateStream = async (
  endpoint: string,
  data: AIRequest,
  onChunk: (chunk: string) => void,
  onDone: () => void,
  onError: (err: Error) => void
): Promise<void> => {
  const token = localStorage.getItem('auth_token');
  try {
    const response = await fetch(`/api/v1${endpoint}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
      body: JSON.stringify(data),
    });

    if (!response.ok) {
      throw new Error(`HTTP error: ${response.status}`);
    }

    const reader = response.body?.getReader();
    if (!reader) {
      throw new Error('No response body');
    }

    const decoder = new TextDecoder();
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      const chunk = decoder.decode(value, { stream: true });
      // Parse SSE lines
      const lines = chunk.split('\n');
      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const data = line.slice(6).trim();
          if (data === '[DONE]') {
            onDone();
            return;
          }
          try {
            const parsed = JSON.parse(data);
            if (parsed.chunk) onChunk(parsed.chunk);
            else if (parsed.result) onChunk(parsed.result);
          } catch {
            // Plain text chunk
            if (data) onChunk(data);
          }
        }
      }
    }
    onDone();
  } catch (err) {
    onError(err instanceof Error ? err : new Error(String(err)));
  }
};

export const aiImproveWritingStream = (
  data: AIRequest,
  onChunk: (chunk: string) => void,
  onDone: () => void,
  onError: (err: Error) => void
) => aiGenerateStream('/ai/improve-writing/stream', data, onChunk, onDone, onError);

export const aiSuggestImpactStream = (
  data: AIRequest,
  onChunk: (chunk: string) => void,
  onDone: () => void,
  onError: (err: Error) => void
) => aiGenerateStream('/ai/suggest-impact/stream', data, onChunk, onDone, onError);

export const aiSuggestRemediationStream = (
  data: AIRequest,
  onChunk: (chunk: string) => void,
  onDone: () => void,
  onError: (err: Error) => void
) => aiGenerateStream('/ai/suggest-remediation/stream', data, onChunk, onDone, onError);

export const aiSuggestDescriptionStream = (
  data: AIRequest,
  onChunk: (chunk: string) => void,
  onDone: () => void,
  onError: (err: Error) => void
) => aiGenerateStream('/ai/suggest-description/stream', data, onChunk, onDone, onError);
