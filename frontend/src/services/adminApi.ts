import {
  AdminUser,
  AdminDocumentItem,
  FlaggedCitation,
  PipelineStatus,
  SystemStats,
  AuditLog,
  AnalyticsData,
  SystemSettings,
  PaginatedResponse,
  AdminFilters,
  DocumentFilters,
  AdminUserDetail,
  CitationOverride,
} from '../types/admin';
import { clearSession, getAccessToken, refreshAccessToken } from './authSession';

const API_BASE_URL = import.meta.env.VITE_API_URL || '/api/v1';

export class AdminApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.name = 'AdminApiError';
    this.status = status;
  }
}

function getAuthHeaders(): Record<string, string> {
  const token = getAccessToken();
  return token ? { Authorization: `Bearer ${token}` } : {};
}

function buildQuery(params: Record<string, unknown>): string {
  const sp = new URLSearchParams();
  Object.entries(params).forEach(([k, v]) => {
    if (v !== undefined && v !== null && v !== '') sp.set(k, String(v));
  });
  const s = sp.toString();
  return s ? `?${s}` : '';
}

/** Single entry point for every admin request: auth header, JSON, 401 refresh retry, error parsing. */
async function request<T>(
  path: string,
  options: { method?: string; body?: unknown; signal?: AbortSignal } = {},
  allowRefresh = true,
): Promise<T> {
  const { method = 'GET', body, signal } = options;
  const headers: Record<string, string> = { ...getAuthHeaders() };
  if (body !== undefined) headers['Content-Type'] = 'application/json';

  const res = await fetch(`${API_BASE_URL}${path}`, {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
    signal,
  });

  if (res.status === 401 && allowRefresh) {
    const refreshed = await refreshAccessToken();
    if (refreshed.status === 'refreshed') {
      return request<T>(path, options, false);
    }
  }

  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const data = await res.json();
      if (typeof data?.detail === 'string') detail = data.detail;
      else if (Array.isArray(data?.detail)) detail = data.detail.map((d: any) => d.msg).join('; ');
    } catch {
      /* non-JSON body */
    }
    if (res.status === 401) {
      clearSession(true);
    }
    throw new AdminApiError(detail, res.status);
  }

  if (res.status === 204) return undefined as T;
  return res.json();
}

export interface FlaggedFilters {
  status?: string;
  override?: string;
  search?: string;
}

export const adminApi = {
  // ─── Identity ───────────────────────────────────────────────────────────
  getMe: (signal?: AbortSignal) =>
    request<{ id: string; name: string; email: string; role: string }>('/auth/me', { signal }),
  // ─── System Stats ───────────────────────────────────────────────────────
  getSystemStats: (signal?: AbortSignal) => request<SystemStats>('/admin/stats', { signal }),

  // ─── Users ──────────────────────────────────────────────────────────────
  getUsers: (filters: AdminFilters = {}, signal?: AbortSignal) =>
    request<PaginatedResponse<AdminUser>>(`/admin/users${buildQuery({ ...filters })}`, { signal }),

  getUserById: (id: string, signal?: AbortSignal) =>
    request<AdminUserDetail>(`/admin/users/${encodeURIComponent(id)}`, { signal }),

  createUser: (payload: { name: string; email: string; password: string; role: string; department: string }) =>
    request<AdminUser>('/admin/users', { method: 'POST', body: payload }),

  updateUser: (id: string, payload: Partial<AdminUser>) =>
    request<AdminUser>(`/admin/users/${encodeURIComponent(id)}`, { method: 'PUT', body: payload }),

  deleteUser: (id: string, transferTo?: string) =>
    request<void>(`/admin/users/${encodeURIComponent(id)}${buildQuery({ transfer_to: transferTo })}`, {
      method: 'DELETE',
    }),

  resetUserPassword: (id: string) =>
    request<{ tempPassword: string }>(`/admin/users/${encodeURIComponent(id)}/reset-password`, { method: 'POST' }),

  // ─── Documents ──────────────────────────────────────────────────────────
  getDocuments: (filters: DocumentFilters = {}, signal?: AbortSignal) =>
    request<PaginatedResponse<AdminDocumentItem>>(`/admin/documents${buildQuery({ ...filters })}`, { signal }),

  deleteDocument: (id: string) =>
    request<void>(`/admin/documents/${encodeURIComponent(id)}`, { method: 'DELETE' }),

  assignDocumentOwner: (docId: string, userId: string) =>
    request<AdminDocumentItem>(`/admin/documents/${encodeURIComponent(docId)}/owner`, {
      method: 'PUT',
      body: { userId },
    }),

  // ─── Citation Reports ───────────────────────────────────────────────────
  getFlaggedCitations: (filters: FlaggedFilters = {}, signal?: AbortSignal) =>
    request<FlaggedCitation[]>(`/admin/citations/flagged${buildQuery({ ...filters })}`, { signal }),

  overrideCitation: (citationId: string, payload: { newStatus: string; reason: string }) =>
    request<CitationOverride>(`/admin/citations/${encodeURIComponent(citationId)}/override`, {
      method: 'POST',
      body: payload,
    }),

  // ─── Pipeline ───────────────────────────────────────────────────────────
  getPipelineStatus: (signal?: AbortSignal) => request<PipelineStatus>('/admin/pipeline', { signal }),

  cancelJob: (jobId: string) =>
    request<void>(`/admin/jobs/${encodeURIComponent(jobId)}/cancel`, { method: 'POST' }),

  // ─── System Settings ────────────────────────────────────────────────────
  getSettings: (signal?: AbortSignal) => request<SystemSettings>('/admin/settings', { signal }),

  updateSettings: (payload: Partial<SystemSettings>) =>
    request<SystemSettings>('/admin/settings', { method: 'PUT', body: payload }),

  // ─── Audit Logs ─────────────────────────────────────────────────────────
  getAuditLogs: (
    filters: { search?: string; action?: string; page?: number; pageSize?: number } = {},
    signal?: AbortSignal,
  ) => request<PaginatedResponse<AuditLog>>(`/admin/audit-logs${buildQuery({ ...filters })}`, { signal }),

  // ─── Analytics ──────────────────────────────────────────────────────────
  getAnalytics: (range: '30d' | '90d' | '1y' = '30d', signal?: AbortSignal) =>
    request<AnalyticsData>(`/admin/analytics${buildQuery({ range })}`, { signal }),
};
