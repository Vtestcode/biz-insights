/**
 * API helper — all calls to the FastAPI backend go through here.
 * In production the frontend is served from the same origin, so
 * we use relative URLs (/api/...).  In dev mode, Vite proxies
 * /api to http://localhost:8000.
 */

const BASE = '/api';

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${url}`, options);
  if (!res.ok) {
    const body = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(body.detail || `HTTP ${res.status}`);
  }
  return res.json();
}

/* ── Types ───────────────────────────────────────────────────────────────── */

export interface ColumnProfile {
  name: string;
  dtype: string;
  null_count: number;
  distinct_count: number;
  min?: number | string | null;
  max?: number | string | null;
  mean?: number | null;
  median?: number | null;
  std?: number | null;
  top_values?: string[];
}

export interface DatasetProfile {
  dataset_id: string;
  filename: string;
  row_count: number;
  column_count: number;
  columns: ColumnProfile[];
  sample_rows: Record<string, unknown>[];
}

export interface InsightItem {
  title: string;
  description: string;
}

export interface KPI {
  name: string;
  formula: string;
  description: string;
}

export interface ChartSpec {
  chart_type: string;
  title: string;
  x: string;
  y: string;
  aggregation: string;
  description: string;
}

export interface InsightsResponse {
  dataset_id: string;
  insights: InsightItem[];
  kpis: KPI[];
  suggested_charts: ChartSpec[];
}

export interface QueryResponse {
  dataset_id: string;
  question: string;
  answer: string;
  result_table: Record<string, unknown>[];
  chart?: ChartSpec | null;
}

/* ── API calls ───────────────────────────────────────────────────────────── */

export async function uploadFile(file: File): Promise<DatasetProfile> {
  const formData = new FormData();
  formData.append('file', file);
  return request<DatasetProfile>('/upload', {
    method: 'POST',
    body: formData,
  });
}

export async function getInsights(datasetId: string): Promise<InsightsResponse> {
  return request<InsightsResponse>('/insights', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ dataset_id: datasetId }),
  });
}

export async function queryDataset(
  datasetId: string,
  question: string,
): Promise<QueryResponse> {
  return request<QueryResponse>('/query', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ dataset_id: datasetId, question }),
  });
}
