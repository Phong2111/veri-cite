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
import {
  mockAdminUsers,
  mockAdminDocuments,
  mockFlaggedCitations,
  mockModuleHealth,
  mockExternalSources,
  mockJobs,
  mockSystemStats,
  mockAuditLogs,
  mockAnalyticsData,
  mockSystemSettings,
} from '../mocks/adminMockData';

const API_BASE_URL = import.meta.env.VITE_API_URL || '/api/v1';
const USE_MOCK = import.meta.env.VITE_USE_MOCK !== 'false';
const delay = (ms: number) => new Promise((r) => setTimeout(r, ms));

function getAuthHeaders(): Record<string, string> {
  const token = localStorage.getItem('auth_token');
  return token ? { Authorization: `Bearer ${token}` } : {};
}

function paginateItems<T>(
  items: T[],
  page: number = 1,
  pageSize: number = 10,
): PaginatedResponse<T> {
  const total = items.length;
  const totalPages = Math.ceil(total / pageSize);
  const start = (page - 1) * pageSize;
  return {
    items: items.slice(start, start + pageSize),
    total,
    page,
    pageSize,
    totalPages,
  };
}

export const adminApi = {
  // ─── System Stats ───────────────────────────────────────────────────────

  async getSystemStats(): Promise<SystemStats> {
    if (USE_MOCK) {
      await delay(400);
      return mockSystemStats;
    }
    const res = await fetch(`${API_BASE_URL}/admin/stats`, { headers: getAuthHeaders() });
    if (!res.ok) throw new Error('Failed to fetch system stats');
    return res.json();
  },

  // ─── Users ──────────────────────────────────────────────────────────────

  async getUsers(filters: AdminFilters = {}): Promise<PaginatedResponse<AdminUser>> {
    if (USE_MOCK) {
      await delay(300);
      let items = [...mockAdminUsers];
      if (filters.search) {
        const q = filters.search.toLowerCase();
        items = items.filter((u) => u.name.toLowerCase().includes(q) || u.email.toLowerCase().includes(q));
      }
      if (filters.role && filters.role !== 'all') {
        items = items.filter((u) => u.role === filters.role);
      }
      if (filters.status && filters.status !== 'all') {
        items = items.filter((u) => u.status === filters.status);
      }
      return paginateItems(items, filters.page, filters.pageSize);
    }
    const params = new URLSearchParams();
    Object.entries(filters).forEach(([k, v]) => v !== undefined && params.set(k, String(v)));
    const res = await fetch(`${API_BASE_URL}/admin/users?${params}`, { headers: getAuthHeaders() });
    if (!res.ok) throw new Error('Failed to fetch users');
    return res.json();
  },

  async getUserById(id: string): Promise<AdminUserDetail> {
    if (USE_MOCK) {
      await delay(300);
      const user = mockAdminUsers.find((u) => u.id === id);
      if (!user) throw new Error('User not found');
      const docs = mockAdminDocuments.filter((d) => d.owner?.id === id);
      const logs = mockAuditLogs.filter((l) => l.userId === id);
      return {
        ...user,
        stats: {
          totalDocuments: docs.length,
          totalCitations: docs.reduce((s, d) => s + d.totalCitations, 0),
          avgIntegrityScore:
            docs.filter((d) => d.integrityScore > 0).length > 0
              ? Math.round(
                  docs.filter((d) => d.integrityScore > 0).reduce((s, d) => s + d.integrityScore, 0) /
                    docs.filter((d) => d.integrityScore > 0).length,
                )
              : 0,
          verified: docs.reduce((s, d) => s + d.verified, 0),
          suspicious: docs.reduce((s, d) => s + d.suspicious, 0),
          hallucinated: docs.reduce((s, d) => s + d.hallucinated, 0),
        },
        documents: docs,
        auditLogs: logs,
      };
    }
    const res = await fetch(`${API_BASE_URL}/admin/users/${id}`, { headers: getAuthHeaders() });
    if (!res.ok) throw new Error('Failed to fetch user');
    return res.json();
  },

  async createUser(payload: { name: string; email: string; password: string; role: string; department: string }): Promise<AdminUser> {
    if (USE_MOCK) {
      await delay(500);
      const newUser: AdminUser = {
        id: `usr-${Date.now()}`,
        ...payload,
        role: payload.role as AdminUser['role'],
        status: 'active',
        createdAt: new Date().toISOString(),
        documentCount: 0,
      };
      mockAdminUsers.push(newUser);
      return newUser;
    }
    const res = await fetch(`${API_BASE_URL}/admin/users`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getAuthHeaders() },
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error('Failed to create user');
    return res.json();
  },

  async updateUser(id: string, payload: Partial<AdminUser>): Promise<AdminUser> {
    if (USE_MOCK) {
      await delay(400);
      const idx = mockAdminUsers.findIndex((u) => u.id === id);
      if (idx === -1) throw new Error('User not found');
      Object.assign(mockAdminUsers[idx], payload);
      return mockAdminUsers[idx];
    }
    const res = await fetch(`${API_BASE_URL}/admin/users/${id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json', ...getAuthHeaders() },
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error('Failed to update user');
    return res.json();
  },

  async deleteUser(id: string, _transferTo?: string): Promise<void> {
    if (USE_MOCK) {
      await delay(500);
      const idx = mockAdminUsers.findIndex((u) => u.id === id);
      if (idx !== -1) mockAdminUsers.splice(idx, 1);
      return;
    }
    const res = await fetch(`${API_BASE_URL}/admin/users/${id}`, {
      method: 'DELETE',
      headers: getAuthHeaders(),
    });
    if (!res.ok) throw new Error('Failed to delete user');
  },

  async resetUserPassword(id: string): Promise<{ tempPassword: string }> {
    if (USE_MOCK) {
      await delay(600);
      return { tempPassword: `Temp@${Math.random().toString(36).slice(2, 10)}` };
    }
    const res = await fetch(`${API_BASE_URL}/admin/users/${id}/reset-password`, {
      method: 'POST',
      headers: getAuthHeaders(),
    });
    if (!res.ok) throw new Error('Failed to reset password');
    return res.json();
  },

  // ─── Documents ──────────────────────────────────────────────────────────

  async getDocuments(filters: DocumentFilters = {}): Promise<PaginatedResponse<AdminDocumentItem>> {
    if (USE_MOCK) {
      await delay(300);
      let items = [...mockAdminDocuments];
      if (filters.search) {
        const q = filters.search.toLowerCase();
        items = items.filter((d) => d.filename.toLowerCase().includes(q));
      }
      if (filters.status && filters.status !== 'all') {
        items = items.filter((d) => d.status === filters.status);
      }
      if (filters.ownerId) {
        items = items.filter((d) => d.owner?.id === filters.ownerId);
      }
      if (filters.integrityMin !== undefined) {
        items = items.filter((d) => d.integrityScore >= filters.integrityMin!);
      }
      if (filters.integrityMax !== undefined) {
        items = items.filter((d) => d.integrityScore <= filters.integrityMax!);
      }
      return paginateItems(items, filters.page, filters.pageSize);
    }
    const params = new URLSearchParams();
    Object.entries(filters).forEach(([k, v]) => v !== undefined && params.set(k, String(v)));
    const res = await fetch(`${API_BASE_URL}/admin/documents?${params}`, { headers: getAuthHeaders() });
    if (!res.ok) throw new Error('Failed to fetch documents');
    return res.json();
  },

  async deleteDocument(id: string): Promise<void> {
    if (USE_MOCK) {
      await delay(400);
      const idx = mockAdminDocuments.findIndex((d) => d.id === id);
      if (idx !== -1) mockAdminDocuments.splice(idx, 1);
      return;
    }
    const res = await fetch(`${API_BASE_URL}/admin/documents/${id}`, {
      method: 'DELETE',
      headers: getAuthHeaders(),
    });
    if (!res.ok) throw new Error('Failed to delete document');
  },

  async assignDocumentOwner(docId: string, userId: string): Promise<AdminDocumentItem> {
    if (USE_MOCK) {
      await delay(400);
      const doc = mockAdminDocuments.find((d) => d.id === docId);
      const user = mockAdminUsers.find((u) => u.id === userId);
      if (!doc || !user) throw new Error('Not found');
      doc.owner = { id: user.id, name: user.name, email: user.email, avatar: user.avatar };
      return doc;
    }
    const res = await fetch(`${API_BASE_URL}/admin/documents/${docId}/owner`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json', ...getAuthHeaders() },
      body: JSON.stringify({ userId }),
    });
    if (!res.ok) throw new Error('Failed to assign owner');
    return res.json();
  },

  // ─── Citation Reports ───────────────────────────────────────────────────

  async getFlaggedCitations(): Promise<FlaggedCitation[]> {
    if (USE_MOCK) {
      await delay(350);
      return mockFlaggedCitations;
    }
    const res = await fetch(`${API_BASE_URL}/admin/citations/flagged`, { headers: getAuthHeaders() });
    if (!res.ok) throw new Error('Failed to fetch citations');
    return res.json();
  },

  async overrideCitation(citationId: string, payload: { newStatus: string; reason: string }): Promise<CitationOverride> {
    if (USE_MOCK) {
      await delay(500);
      const override: CitationOverride = {
        id: `ovr-${Date.now()}`,
        citationId,
        documentId: 'doc-unknown',
        documentFilename: 'unknown.pdf',
        originalStatus: 'SUSPICIOUS',
        newStatus: payload.newStatus,
        reason: payload.reason,
        reviewerId: 'usr-1',
        reviewerName: 'Phong Vo',
        createdAt: new Date().toISOString(),
      };
      const cit = mockFlaggedCitations.find((c) => c.id === citationId);
      if (cit) cit.override = override;
      return override;
    }
    const res = await fetch(`${API_BASE_URL}/admin/citations/${citationId}/override`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...getAuthHeaders() },
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error('Failed to override citation');
    return res.json();
  },

  // ─── Pipeline ───────────────────────────────────────────────────────────

  async getPipelineStatus(): Promise<PipelineStatus> {
    if (USE_MOCK) {
      await delay(200);
      return {
        modules: mockModuleHealth,
        externalSources: mockExternalSources,
        activeJobs: mockJobs.filter((j) => j.status === 'running').length,
        jobs: mockJobs,
      };
    }
    const res = await fetch(`${API_BASE_URL}/admin/pipeline`, { headers: getAuthHeaders() });
    if (!res.ok) throw new Error('Failed to fetch pipeline status');
    return res.json();
  },

  async cancelJob(jobId: string): Promise<void> {
    if (USE_MOCK) {
      await delay(300);
      const job = mockJobs.find((j) => j.id === jobId);
      if (job) job.status = 'cancelled';
      return;
    }
    const res = await fetch(`${API_BASE_URL}/admin/jobs/${jobId}/cancel`, {
      method: 'POST',
      headers: getAuthHeaders(),
    });
    if (!res.ok) throw new Error('Failed to cancel job');
  },

  // ─── System Settings ────────────────────────────────────────────────────

  async getSettings(): Promise<SystemSettings> {
    if (USE_MOCK) {
      await delay(250);
      return mockSystemSettings;
    }
    const res = await fetch(`${API_BASE_URL}/admin/settings`, { headers: getAuthHeaders() });
    if (!res.ok) throw new Error('Failed to fetch settings');
    return res.json();
  },

  async updateSettings(payload: Partial<SystemSettings>): Promise<SystemSettings> {
    if (USE_MOCK) {
      await delay(500);
      Object.assign(mockSystemSettings, payload);
      return mockSystemSettings;
    }
    const res = await fetch(`${API_BASE_URL}/admin/settings`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json', ...getAuthHeaders() },
      body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error('Failed to update settings');
    return res.json();
  },

  // ─── Audit Logs ─────────────────────────────────────────────────────────

  async getAuditLogs(filters: { search?: string; action?: string; page?: number; pageSize?: number } = {}): Promise<PaginatedResponse<AuditLog>> {
    if (USE_MOCK) {
      await delay(300);
      let items = [...mockAuditLogs];
      if (filters.search) {
        const q = filters.search.toLowerCase();
        items = items.filter(
          (l) =>
            l.userName?.toLowerCase().includes(q) ||
            l.action.toLowerCase().includes(q) ||
            l.targetLabel?.toLowerCase().includes(q),
        );
      }
      if (filters.action && filters.action !== 'all') {
        items = items.filter((l) => l.action === filters.action);
      }
      return paginateItems(items, filters.page, filters.pageSize);
    }
    const params = new URLSearchParams();
    Object.entries(filters).forEach(([k, v]) => v !== undefined && params.set(k, String(v)));
    const res = await fetch(`${API_BASE_URL}/admin/audit-logs?${params}`, { headers: getAuthHeaders() });
    if (!res.ok) throw new Error('Failed to fetch audit logs');
    return res.json();
  },

  // ─── Analytics ──────────────────────────────────────────────────────────

  async getAnalytics(): Promise<AnalyticsData> {
    if (USE_MOCK) {
      await delay(400);
      return mockAnalyticsData;
    }
    const res = await fetch(`${API_BASE_URL}/admin/analytics`, { headers: getAuthHeaders() });
    if (!res.ok) throw new Error('Failed to fetch analytics');
    return res.json();
  },
};
