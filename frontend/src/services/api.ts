import {
  AnalysisReport,
  DocumentItem,
  DocumentStats,
  User,
  AnalysisSettings,
  AnalysisStepId,
  NotificationListResponse,
} from '../types';
import {
  mockCurrentUser,
  mockDocuments,
  mockReports,
  mockSettings,
} from '../mocks/mockData';
import {
  clearSession,
  extractUserProfile,
  getAccessToken,
  getRefreshToken,
  refreshAccessToken,
  revokeAndClearSession,
  saveSession,
} from './authSession';

// Central API Configuration
const API_BASE_URL = import.meta.env.VITE_API_URL || '/api/v1';
// Opt-in mock mode only: set VITE_USE_MOCK=true explicitly for offline UI demos
const USE_MOCK = import.meta.env.VITE_USE_MOCK === 'true';
export const IS_MOCK_MODE = USE_MOCK;

// Delay utility to simulate realistic network latency
const delay = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

/**
 * Parse FastAPI error detail (string, validation error list, or nested object).
 */
async function extractErrorDetail(response: Response, fallback: string): Promise<string> {
  try {
    const data = await response.json();
    if (typeof data?.detail === 'string' && data.detail.trim()) {
      return data.detail;
    }
    if (Array.isArray(data?.detail) && data.detail.length > 0) {
      return data.detail
        .map((item: { msg?: string }) => item?.msg)
        .filter(Boolean)
        .join('; ') || fallback;
    }
    if (typeof data?.detail?.message === 'string' && data.detail.message.trim()) {
      return data.detail.message;
    }
    if (typeof data?.message === 'string' && data.message.trim()) {
      return data.message;
    }
  } catch {
    /* non-JSON body */
  }
  return fallback;
}

/**
 * fetchWithRetry — wraps fetch with exponential-backoff retry.
 *
 * Handles ERR_EMPTY_RESPONSE that occurs when the backend is still starting up
 * (e.g. pre-warming ML models in the lifespan hook). Retries up to `maxRetries`
 * times with increasing wait intervals before giving up.
 */
/**
 * Returns Authorization header with stored JWT token if present.
 */
function getAuthHeaders(): Record<string, string> {
  const token = getAccessToken();
  return token ? { Authorization: `Bearer ${token}` } : {};
}

/**
 * fetchWithRetry — wraps fetch with exponential-backoff retry, auto JWT Bearer injection,
 * and transparent single-flight 401 token refresh.
 */
async function fetchWithRetry(
  input: RequestInfo,
  init?: RequestInit,
  maxRetries = 4,
  allowAuthRefresh = true,
): Promise<Response> {
  let lastError: unknown;
  for (let attempt = 0; attempt <= maxRetries; attempt++) {
    const authHeaders = getAuthHeaders();
    const mergedInit: RequestInit = {
      ...init,
      headers: {
        ...authHeaders,
        ...(init?.headers || {}),
      },
    };
    try {
      const res = await fetch(input, mergedInit);
      if (res.status === 401 && allowAuthRefresh && !USE_MOCK) {
        const refreshed = await refreshAccessToken();
        if (refreshed.status === 'refreshed') {
          return fetchWithRetry(input, init, 0, false);
        }
      }
      return res;
    } catch (err) {
      lastError = err;
      if (attempt < maxRetries) {
        const wait = 1000 * 2 ** attempt; // 1s, 2s, 4s, 8s
        console.warn(
          `[api] fetch failed (attempt ${attempt + 1}/${maxRetries + 1}), retrying in ${wait}ms…`,
          err,
        );
        await delay(wait);
      }
    }
  }
  throw lastError;
}

export type SessionRestoreResult =
  | { status: 'authenticated'; user: User }
  | { status: 'unauthenticated' }
  | { status: 'offline' };

export const api = {
  /**
   * User Authentication
   */
  async login(email: string, _password: string, rememberMe = true): Promise<User> {
    if (USE_MOCK) {
      await delay(400);
      return {
        ...mockCurrentUser,
        email,
      };
    }
    const response = await fetch(`${API_BASE_URL}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password: _password, remember_me: rememberMe }),
    });
    if (!response.ok) {
      throw new Error(await extractErrorDetail(response, 'Invalid email or password'));
    }
    const data = await response.json();
    const user = extractUserProfile(data);
    saveSession({
      accessToken: data.access_token,
      refreshToken: data.refresh_token,
      user,
      remember: rememberMe,
    });
    return user;
  },

  async register(
    name: string,
    email: string,
    _password: string,
    rememberMe = true,
  ): Promise<User> {
    if (USE_MOCK) {
      await delay(400);
      return {
        ...mockCurrentUser,
        name,
        email,
      };
    }
    const response = await fetch(`${API_BASE_URL}/auth/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, email, password: _password, remember_me: rememberMe }),
    });
    if (!response.ok) {
      throw new Error(await extractErrorDetail(response, 'Registration failed'));
    }
    const data = await response.json();
    const user = extractUserProfile(data);
    saveSession({
      accessToken: data.access_token,
      refreshToken: data.refresh_token,
      user,
      remember: rememberMe,
    });
    return user;
  },

  logout(): void {
    revokeAndClearSession();
  },

  /**
   * Restore previously signed-in session on app startup / reload.
   * Uses valid access token when available, otherwise silently exchanges
   * the persistent refresh token for a fresh session (auto-login).
   */
  async restoreSession(): Promise<SessionRestoreResult> {
    if (USE_MOCK) {
      return { status: 'authenticated', user: mockCurrentUser };
    }

    const accessToken = getAccessToken();
    const refreshToken = getRefreshToken();
    if (!accessToken && !refreshToken) {
      return { status: 'unauthenticated' };
    }

    // If only refresh token is present, exchange it directly
    if (!accessToken && refreshToken) {
      const refreshed = await refreshAccessToken();
      if (refreshed.status === 'refreshed') {
        return { status: 'authenticated', user: refreshed.user };
      }
      if (refreshed.status === 'network_error') {
        return { status: 'offline' };
      }
      return { status: 'unauthenticated' };
    }

    // Verify existing access token first; on 401 fall back to single-flight refresh
    try {
      const response = await fetchWithRetry(`${API_BASE_URL}/auth/me`, undefined, 2, false);
      if (response.ok) {
        const data = await response.json();
        const user = extractUserProfile(data);
        saveSession({ user });
        return { status: 'authenticated', user };
      }

      if (response.status === 401) {
        const refreshed = await refreshAccessToken();
        if (refreshed.status === 'refreshed') {
          return { status: 'authenticated', user: refreshed.user };
        }
        if (refreshed.status === 'network_error') {
          return { status: 'offline' };
        }
        return { status: 'unauthenticated' };
      }

      if (response.status === 403) {
        clearSession(true);
        return { status: 'unauthenticated' };
      }

      return { status: 'offline' };
    } catch {
      return { status: 'offline' };
    }
  },

  async getCurrentUser(): Promise<User> {
    if (USE_MOCK) {
      await delay(150);
      return mockCurrentUser;
    }
    const response = await fetchWithRetry(`${API_BASE_URL}/auth/me`);
    if (!response.ok) {
      throw new Error(await extractErrorDetail(response, 'Failed to fetch user'));
    }
    const data = await response.json();
    const user = extractUserProfile(data);
    saveSession({ user });
    return user;
  },

  async updateProfile(payload: {
    name?: string;
    email?: string;
    department?: string;
  }): Promise<User> {
    if (USE_MOCK) {
      await delay(200);
      Object.assign(mockCurrentUser, payload);
      window.dispatchEvent(new CustomEvent('vericite:user-updated', { detail: { ...mockCurrentUser } }));
      return { ...mockCurrentUser };
    }
    const response = await fetchWithRetry(`${API_BASE_URL}/auth/me`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (!response.ok) {
      throw new Error(await extractErrorDetail(response, 'Failed to update profile'));
    }
    const data = await response.json();
    const user = extractUserProfile(data);
    saveSession({
      accessToken: data.access_token,
      user,
    });
    return user;
  },

  async changePassword(
    currentPassword: string,
    newPassword: string,
  ): Promise<{ message: string }> {
    if (USE_MOCK) {
      await delay(200);
      return { message: 'Password updated successfully' };
    }
    const response = await fetchWithRetry(`${API_BASE_URL}/auth/password`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ currentPassword, newPassword }),
    });
    if (!response.ok) {
      throw new Error(await extractErrorDetail(response, 'Failed to update password'));
    }
    const data = await response.json();
    if (data.access_token || data.refresh_token) {
      saveSession({
        accessToken: data.access_token,
        refreshToken: data.refresh_token,
      });
    }
    return data;
  },

  /**
   * Document Management
   */
  async getDocuments(): Promise<DocumentItem[]> {
    if (USE_MOCK) {
      await delay(300);
      return [...mockDocuments];
    }
    const response = await fetchWithRetry(`${API_BASE_URL}/documents`);
    if (!response.ok) throw new Error('Failed to fetch documents');
    return response.json();
  },

  async getDocumentStats(): Promise<DocumentStats> {
    if (USE_MOCK) {
      await delay(200);
      const totalCitations = mockDocuments.reduce((a, d) => a + d.totalCitations, 0);
      const verified = mockDocuments.reduce((a, d) => a + d.verified, 0);
      const suspicious = mockDocuments.reduce((a, d) => a + d.suspicious, 0);
      const hallucinated = mockDocuments.reduce((a, d) => a + d.hallucinated, 0);
      const avgIntegrityScore = Math.round(
        mockDocuments.reduce((a, d) => a + d.integrityScore, 0) / (mockDocuments.length || 1),
      );
      return {
        totalDocuments: mockDocuments.length,
        totalCitations,
        verified,
        suspicious,
        hallucinated,
        avgIntegrityScore,
      };
    }
    const response = await fetchWithRetry(`${API_BASE_URL}/documents/stats`);
    if (!response.ok) throw new Error('Failed to fetch document stats');
    return response.json();
  },

  async getDocument(id: string): Promise<DocumentItem | undefined> {
    if (USE_MOCK) {
      await delay(200);
      return mockDocuments.find((d) => d.id === id);
    }
    const response = await fetchWithRetry(`${API_BASE_URL}/documents/${id}`);
    if (!response.ok) throw new Error('Document not found');
    return response.json();
  },

  /**
   * Analysis Reports
   */
  async getAnalysisReport(reportOrDocId: string, lang?: 'vi' | 'en'): Promise<AnalysisReport> {
    if (USE_MOCK) {
      await delay(350);
      // Support matching either documentId or reportId
      const report =
        mockReports[reportOrDocId] ||
        Object.values(mockReports).find(
          (r) => r.id === reportOrDocId || r.documentId === reportOrDocId
        ) ||
        mockReports['doc-1'];
      return report;
    }
    const qs = lang ? `?lang=${encodeURIComponent(lang)}` : '';
    const response = await fetchWithRetry(`${API_BASE_URL}/reports/${reportOrDocId}${qs}`);
    if (!response.ok) throw new Error('Failed to fetch analysis report');
    return response.json();
  },

  async exportReportPdf(
    reportId: string,
    filename?: string,
    mode: 'summary' | 'full' = 'summary',
    lang: 'vi' | 'en' = 'vi'
  ): Promise<void> {
    if (USE_MOCK) {
      await delay(400);
      window.print();
      return;
    }
    const response = await fetchWithRetry(
      `${API_BASE_URL}/reports/${reportId}/export-pdf?mode=${mode}&lang=${lang}`
    );
    if (!response.ok) {
      throw new Error(`Failed to export PDF: ${response.statusText}`);
    }
    const blob = await response.blob();
    const downloadUrl = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = downloadUrl;
    const safeName = filename ? filename.replace(/\.[^/.]+$/, '') : reportId;
    const modeSuffix = mode === 'full' ? 'FullAudit' : 'Summary';
    link.download = `VeriCite_${safeName}_${modeSuffix}.pdf`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    window.URL.revokeObjectURL(downloadUrl);
  },

  async getHistory(): Promise<DocumentItem[]> {
    if (USE_MOCK) {
      await delay(250);
      return [...mockDocuments];
    }
    const response = await fetchWithRetry(`${API_BASE_URL}/history`);
    if (!response.ok) throw new Error('Failed to fetch history');
    return response.json();
  },

  /**
   * Upload & Progressive Analysis Simulation
   * Simulates the 4-stage neuro-symbolic pipeline with realistic progression
   */
  async uploadAndAnalyze(
    file: File,
    onStepChange?: (step: AnalysisStepId, progressPercent: number) => void
  ): Promise<AnalysisReport> {
    if (USE_MOCK) {
      // Step 1: Extracting citations (Symbolic parser)
      onStepChange?.('extract', 25);
      await delay(700);

      // Step 2: Checking academic sources (CrossRef, Semantic Scholar, OpenAlex)
      onStepChange?.('verify', 55);
      await delay(900);

      // Step 3: Comparing citation context (Sentence-BERT neuro similarity)
      onStepChange?.('compare', 80);
      await delay(800);

      // Step 4: Generating report (Decision engine)
      onStepChange?.('report', 100);
      await delay(500);

      // Return simulated newly analyzed report
      const baseReport = mockReports['doc-1'];
      const newReport: AnalysisReport = {
        ...baseReport,
        id: `rep-${Date.now()}`,
        documentId: `doc-${Date.now()}`,
        filename: file.name,
        fileSize: `${(file.size / (1024 * 1024)).toFixed(1)} MB`,
        uploadDate: 'Just now',
      };

      // BUG-008 FIX: Add newly analyzed document to mockDocuments so it
      // appears in the Documents list when the user navigates back.
      mockDocuments.unshift({
        id: newReport.id,
        filename: newReport.filename,
        fileSize: newReport.fileSize ?? `${(file.size / (1024 * 1024)).toFixed(1)} MB`,
        uploadDate: newReport.uploadDate,
        status: 'COMPLETED',
        totalCitations: newReport.totalCitations,
        verified: newReport.verified,
        suspicious: newReport.suspicious,
        hallucinated: newReport.hallucinated,
        integrityScore: newReport.integrityScore,
      });
      // Also register in mockReports so getAnalysisReport(id) works
      mockReports[newReport.id] = newReport;

      return newReport;
    }

    const formData = new FormData();
    formData.append('file', file);

    // ── Real Backend: Asynchronous Job with SSE + Polling fallback ──────────
    try {
      const asyncResponse = await fetchWithRetry(
        `${API_BASE_URL}/documents/upload-async`,
        {
          method: 'POST',
          body: formData,
        },
        0,
        true,
      );
      const token = getAccessToken();

      if (asyncResponse.ok) {
        const jobData = await asyncResponse.json();
        const jobId = jobData.job_id;

        return await new Promise<AnalysisReport>((resolve, reject) => {
          let isFinished = false;
          let eventSource: EventSource | null = null;
          let pollTimer: ReturnType<typeof setInterval> | null = null;

          const cleanup = () => {
            if (eventSource) {
              eventSource.close();
              eventSource = null;
            }
            if (pollTimer) {
              clearInterval(pollTimer);
              pollTimer = null;
            }
          };

          const handleComplete = (result: AnalysisReport) => {
            if (isFinished) return;
            isFinished = true;
            cleanup();
            onStepChange?.('report', 100);
            window.dispatchEvent(new CustomEvent('vericite:notifications-refresh'));
            resolve(result);
          };

          const handleFail = (errorMsg: string) => {
            if (isFinished) return;
            isFinished = true;
            cleanup();
            reject(new Error(errorMsg || 'Analysis job failed'));
          };

          const handleProgressUpdate = (step: string, progress: number) => {
            const validStep: AnalysisStepId =
              step === 'extract' || step === 'verify' || step === 'compare' || step === 'report'
                ? step
                : 'extract';
            onStepChange?.(validStep, progress);
          };

          const startPollingFallback = () => {
            if (pollTimer || isFinished) return;
            pollTimer = setInterval(async () => {
              try {
                const pollResp = await fetchWithRetry(`${API_BASE_URL}/jobs/${jobId}`);
                if (!pollResp.ok) return;
                const pollData = await pollResp.json();
                handleProgressUpdate(pollData.step, pollData.progress);

                if (pollData.status === 'completed' && pollData.result) {
                  handleComplete(pollData.result);
                } else if (pollData.status === 'failed' || pollData.status === 'cancelled') {
                  handleFail(pollData.error || pollData.message || 'Analysis job cancelled');
                }
              } catch (e) {
                console.error('Polling error', e);
              }
            }, 500);
          };

          // 1. Thử kết nối Server-Sent Events (SSE)
          try {
            const sseUrl = token
              ? `${API_BASE_URL}/jobs/${jobId}/events?token=${encodeURIComponent(token)}`
              : `${API_BASE_URL}/jobs/${jobId}/events`;
            eventSource = new EventSource(sseUrl);
            eventSource.onmessage = (event) => {
              try {
                const data = JSON.parse(event.data);
                handleProgressUpdate(data.step, data.progress);

                if (data.status === 'completed' && data.result) {
                  handleComplete(data.result);
                } else if (data.status === 'failed' || data.status === 'cancelled') {
                  handleFail(data.error || data.message || 'Analysis job cancelled');
                }
              } catch (err) {
                console.warn('Error parsing SSE event data:', err);
              }
            };

            eventSource.onerror = () => {
              // Khi SSE gặp sự cố hoặc kết nối bị đóng, chuyển ngay sang Polling
              if (eventSource) {
                eventSource.close();
                eventSource = null;
              }
              startPollingFallback();
            };
          } catch {
            startPollingFallback();
          }
        });
      }
      if (!asyncResponse.ok) {
        // Only fall back to synchronous upload if async endpoint is unsupported (404/405).
        // Client validation errors (400/401/403/413/422) must be surfaced directly.
        if (asyncResponse.status !== 404 && asyncResponse.status !== 405) {
          throw new Error(
            await extractErrorDetail(asyncResponse, `Upload failed (${asyncResponse.status})`),
          );
        }
      }
    } catch (e) {
      // Re-throw real HTTP / validation / job errors instead of silently retrying sync upload
      if (e instanceof Error && !/failed to fetch|networkerror/i.test(e.message)) {
        throw e;
      }
      console.warn('Async upload unavailable, fallback to sync upload:', e);
    }

    // ── Fallback: Monolithic Synchronous Upload ──────────────────────────────
    const response = await fetchWithRetry(`${API_BASE_URL}/documents/upload`, {
      method: 'POST',
      body: formData,
    });
    if (!response.ok) {
      throw new Error(await extractErrorDetail(response, 'Upload analysis failed'));
    }
    const reportData = await response.json();
    window.dispatchEvent(new CustomEvent('vericite:notifications-refresh'));
    return reportData;
  },

  /**
   * Settings
   */
  async getSettings(): Promise<AnalysisSettings> {
    if (USE_MOCK) {
      await delay(150);
      return { ...mockSettings };
    }
    const response = await fetchWithRetry(`${API_BASE_URL}/settings`);
    if (!response.ok) {
      throw new Error(await extractErrorDetail(response, 'Failed to fetch settings'));
    }
    return response.json();
  },

  async updateSettings(
    newSettings: Partial<AnalysisSettings> & { resetToDefaults?: boolean },
  ): Promise<AnalysisSettings> {
    if (USE_MOCK) {
      await delay(200);
      Object.assign(mockSettings, newSettings);
      return { ...mockSettings };
    }
    const response = await fetchWithRetry(`${API_BASE_URL}/settings`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(newSettings),
    });
    if (!response.ok) {
      throw new Error(await extractErrorDetail(response, 'Failed to update settings'));
    }
    return response.json();
  },

  /**
   * In-app Notifications
   */
  async getNotifications(unreadOnly = false, limit = 25): Promise<NotificationListResponse> {
    if (USE_MOCK) {
      await delay(100);
      return { items: [], unreadCount: 0 };
    }
    const qs = new URLSearchParams();
    if (unreadOnly) qs.set('unreadOnly', 'true');
    qs.set('limit', String(limit));
    const response = await fetchWithRetry(`${API_BASE_URL}/notifications?${qs.toString()}`);
    if (!response.ok) {
      throw new Error(await extractErrorDetail(response, 'Failed to fetch notifications'));
    }
    return response.json();
  },

  async markNotificationsRead(
    ids?: string[],
  ): Promise<{ updated: number; unreadCount: number }> {
    if (USE_MOCK) {
      return { updated: 0, unreadCount: 0 };
    }
    const response = await fetchWithRetry(`${API_BASE_URL}/notifications/read`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ ids: ids ?? null }),
    });
    if (!response.ok) {
      throw new Error(await extractErrorDetail(response, 'Failed to mark notifications read'));
    }
    return response.json();
  },
};
