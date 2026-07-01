/**
 * API 客户端 — 与 FastAPI 后端通信
 */
const BASE_URL = '/api/v1';

interface RequestOptions {
  method?: string;
  body?: unknown;
  params?: Record<string, string>;
}

async function request<T>(path: string, opts: RequestOptions = {}): Promise<T> {
  const { method = 'GET', body, params } = opts;

  let url = `${BASE_URL}${path}`;
  if (params) {
    const qs = new URLSearchParams(params).toString();
    url += `?${qs}`;
  }

  const res = await fetch(url, {
    method,
    headers: body ? { 'Content-Type': 'application/json' } : undefined,
    body: body ? JSON.stringify(body) : undefined,
  });

  if (!res.ok) {
    const text = await res.text();
    throw new Error(`API ${res.status}: ${text}`);
  }

  return res.json();
}

// ─── 类型 ───

export type DebugLevel = 'PURE_MOCK' | 'SEMI_MOCK' | 'FULL_PROD';

export interface AuditRecord {
  record_id: number;
  dept_id: string;
  operator: string;
  associated_no: string | null;
  total_amount: number;
  raw_ocr_text: string | null;
  llm_payload: Record<string, unknown> | null;
  status: string;
  is_anomaly: boolean;
  anomaly_type: string | null;
  batch_id: string | null;
  created_at: string;
  updated_at: string;
}

export interface MockUploadResponse {
  batch_id: string;
  records: AuditRecord[];
  debug_level: DebugLevel;
  llm_latency_ms: number | null;
}

export interface MockUploadRequest {
  dept_id: string;
  debug_level: DebugLevel;
  count: number;
}

// ─── API 方法 ───

export async function mockUpload(body: MockUploadRequest): Promise<MockUploadResponse> {
  return request<MockUploadResponse>('/upload/mock', {
    method: 'POST',
    body,
  });
}

export async function batchStatus(batchId: string) {
  return request(`/upload/batch/${batchId}/status`);
}
