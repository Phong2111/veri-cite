import {
  AnalysisReport,
  DocumentItem,
  User,
  AnalysisSettings,
  AnalysisStepId,
} from '../types';
import {
  mockCurrentUser,
  mockDocuments,
  mockReports,
  mockSettings,
} from '../mocks/mockData';

// Central API Configuration
const API_BASE_URL = import.meta.env.VITE_API_URL || '/api/v1';
// Auto-detect: set VITE_USE_MOCK=false in docker-compose to use real backend
const USE_MOCK = import.meta.env.VITE_USE_MOCK !== 'false';

// Delay utility to simulate realistic network latency
const delay = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

/**
 * fetchWithRetry — wraps fetch with exponential-backoff retry.
 *
 * Handles ERR_EMPTY_RESPONSE that occurs when the backend is still starting up
 * (e.g. pre-warming ML models in the lifespan hook). Retries up to `maxRetries`
 * times with increasing wait intervals before giving up.
 */
async function fetchWithRetry(
  input: RequestInfo,
  init?: RequestInit,
  maxRetries = 4,
): Promise<Response> {
  let lastError: unknown;
  for (let attempt = 0; attempt <= maxRetries; attempt++) {
    try {
      const res = await fetch(input, init);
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

export const api = {
  /**
   * User Authentication
   */
  async login(email: string, _password: string): Promise<User> {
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
      body: JSON.stringify({ email, password: _password }),
    });
    if (!response.ok) throw new Error('Invalid credentials');
    return response.json();
  },

  async register(name: string, email: string, _password: string): Promise<User> {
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
      body: JSON.stringify({ name, email, password: _password }),
    });
    if (!response.ok) throw new Error('Registration failed');
    return response.json();
  },

  async getCurrentUser(): Promise<User> {
    if (USE_MOCK) {
      await delay(150);
      return mockCurrentUser;
    }
    const response = await fetchWithRetry(`${API_BASE_URL}/auth/me`);
    if (!response.ok) throw new Error('Failed to fetch user');
    return response.json();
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
  async getAnalysisReport(reportOrDocId: string): Promise<AnalysisReport> {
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
    const response = await fetchWithRetry(`${API_BASE_URL}/reports/${reportOrDocId}`);
    if (!response.ok) throw new Error('Failed to fetch analysis report');
    return response.json();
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
    const response = await fetchWithRetry(`${API_BASE_URL}/documents/upload`, {
      method: 'POST',
      body: formData,
    });
    if (!response.ok) throw new Error('Upload analysis failed');
    return response.json();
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
    if (!response.ok) throw new Error('Failed to fetch settings');
    return response.json();
  },

  async updateSettings(newSettings: Partial<AnalysisSettings>): Promise<AnalysisSettings> {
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
    if (!response.ok) throw new Error('Failed to update settings');
    return response.json();
  },
};
