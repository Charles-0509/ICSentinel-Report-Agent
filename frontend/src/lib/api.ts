import type { AnalysisResult } from './types';

export const API_BASE = import.meta.env.VITE_API_BASE ?? 'http://127.0.0.1:8000';

async function parseResponse(response: Response) {
  if (!response.ok) {
    const contentType = response.headers.get('content-type') ?? '';
    if (contentType.includes('application/json')) {
      const body = await response.json();
      throw new Error(typeof body.detail === 'string' ? body.detail : JSON.stringify(body.detail));
    }
    throw new Error(`${response.status} ${response.statusText}`);
  }
  return response.json();
}

export async function analyzePayload(payload: unknown): Promise<AnalysisResult> {
  const response = await fetch(`${API_BASE}/api/reports/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  return parseResponse(response);
}

export async function uploadJson(file: File): Promise<AnalysisResult> {
  const form = new FormData();
  form.append('file', file);
  const response = await fetch(`${API_BASE}/api/reports/upload`, {
    method: 'POST',
    body: form,
  });
  return parseResponse(response);
}

export async function loadSample(): Promise<unknown> {
  const response = await fetch(`${API_BASE}/api/schema/sample`);
  return parseResponse(response);
}

export function downloadUrl(path: string): string {
  return `${API_BASE}${path}`;
}
