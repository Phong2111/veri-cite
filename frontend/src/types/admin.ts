// ─── Admin Panel Type Definitions ─────────────────────────────────────────

export type UserRole = 'admin' | 'lecturer' | 'student';
export type UserStatus = 'active' | 'locked';
export type JobStatus = 'pending' | 'processing' | 'running' | 'completed' | 'failed' | 'cancelled';
export type ModuleStatus = 'healthy' | 'degraded' | 'offline';
export type AuditAction =
  | 'LOGIN_SUCCESS'
  | 'LOGIN_FAIL'
  | 'REGISTER'
  | 'UPLOAD_DOCUMENT'
  | 'DELETE_DOCUMENT'
  | 'DELETE_USER'
  | 'CREATE_USER'
  | 'UPDATE_USER'
  | 'LOCK_USER'
  | 'UNLOCK_USER'
  | 'CHANGE_ROLE'
  | 'CHANGE_SETTINGS'
  | 'CITATION_OVERRIDE'
  | 'RESET_PASSWORD'
  | 'ASSIGN_OWNER'
  | 'UPDATE_PROFILE'
  | 'CHANGE_PASSWORD'
  | 'UPDATE_USER_SETTINGS';

// ─── System Stats ─────────────────────────────────────────────────────────

export interface SystemStats {
  totalUsers: number;
  totalDocuments: number;
  totalCitations: number;
  avgIntegrityScore: number;
  citationBreakdown: {
    verified: number;
    suspicious: number;
    hallucinated: number;
    unverifiable: number;
  };
  uploadTrend: { date: string; count: number }[];
  recentIssues: AdminDocumentItem[];
}

// ─── Admin User ───────────────────────────────────────────────────────────

export interface AdminUser {
  id: string;
  name: string;
  email: string;
  avatar?: string;
  role: UserRole;
  department: string;
  status: UserStatus;
  lastLogin?: string;
  createdAt: string;
  documentCount: number;
}

export interface AdminUserDetail extends AdminUser {
  stats: {
    totalDocuments: number;
    totalCitations: number;
    avgIntegrityScore: number;
    verified: number;
    suspicious: number;
    hallucinated: number;
  };
  documents: AdminDocumentItem[];
  auditLogs: AuditLog[];
}

export interface CreateUserPayload {
  name: string;
  email: string;
  password: string;
  role: UserRole;
  department: string;
}

export interface UpdateUserPayload {
  name?: string;
  department?: string;
  role?: UserRole;
  status?: UserStatus;
}

// ─── Admin Document ───────────────────────────────────────────────────────

export interface AdminDocumentItem {
  id: string;
  filename: string;
  fileSize: string;
  uploadDate: string;
  createdAt?: string;
  status: 'COMPLETED' | 'PROCESSING' | 'FAILED';
  totalCitations: number;
  verified: number;
  suspicious: number;
  hallucinated: number;
  integrityScore: number;
  owner?: {
    id: string;
    name: string;
    email: string;
    avatar?: string;
  };
}

// ─── Citation Override ────────────────────────────────────────────────────

export interface CitationOverride {
  id: string;
  citationId: string;
  documentId: string;
  documentFilename: string;
  originalStatus: string;
  newStatus: string;
  reason: string;
  reviewerId: string;
  reviewerName: string;
  createdAt: string;
}

export interface FlaggedCitation {
  id: string;
  citationText: string;
  status: 'SUSPICIOUS' | 'HALLUCINATED' | string;
  confidence: number;
  documentId: string;
  documentFilename: string;
  owner: { id: string; name: string };
  flagged: boolean;
  override?: CitationOverride;
  createdAt: string;
}

// ─── Pipeline / Jobs ──────────────────────────────────────────────────────

export interface BackgroundJob {
  id: string;
  type: string;
  documentId?: string;
  documentFilename?: string;
  status: JobStatus;
  progress: number; // 0–100
  startedAt: string;
  completedAt?: string;
  durationMs?: number;
  errorMessage?: string;
  step?: string;
  message?: string;
}

export interface ModuleHealth {
  name: string;
  displayName: string;
  status: ModuleStatus;
  latencyMs?: number;
  modelLoaded?: boolean;
  lastCheck: string;
}

export interface ExternalSourceHealth {
  name: string;
  displayName: string;
  status: ModuleStatus;
  cacheSize?: number;
  lastPing: string;
  responseTimeMs?: number;
}

export interface PipelineStatus {
  modules: ModuleHealth[];
  externalSources: ExternalSourceHealth[];
  activeJobs: number;
  jobs: BackgroundJob[];
}

// ─── System Settings ──────────────────────────────────────────────────────

export type IntegrationKeySource = 'database' | 'env' | 'none';

export interface SystemSettings {
  /** Read-only: true when the server has SMTP_HOST configured (email can actually be sent). */
  smtpConfigured?: boolean;
  /** Read-only: source of active API keys ('database' | 'env' | 'none'). */
  semanticScholarKeySource?: IntegrationKeySource;
  coreKeySource?: IntegrationKeySource;
  uploadPolicy: {
    maxFileSizeMB: number;
    allowedFormats: string[];
  };
  analysisDefaults: {
    similarityThreshold: number;
    citationStyle: 'APA' | 'IEEE' | 'UNKNOWN';
    multilingualSimilarityThreshold?: number;
    multilingualNliEnabled?: boolean;
  };
  notifications: {
    emailNotificationsEnabled: boolean;
    notifyOnComplete: boolean;
  };
  security: {
    allowPublicRegistration: boolean;
    jwtExpireMinutes: number;
  };
  integrations: {
    openAlexMailto: string;
    semanticScholarApiKey: string;
    vnLocalEnabled?: boolean;
    doajEnabled?: boolean;
    coreApiKey?: string;
    clearSemanticScholarApiKey?: boolean;
    clearCoreApiKey?: boolean;
  };
}

// ─── Audit Logs ───────────────────────────────────────────────────────────

export interface AuditLog {
  id: string;
  userId?: string;
  userName?: string;
  action: AuditAction;
  targetType?: string;
  targetId?: string;
  targetLabel?: string;
  detail?: string;
  ip?: string;
  createdAt: string;
}

// ─── Analytics ────────────────────────────────────────────────────────────

export interface AnalyticsData {
  hallucinationTrend: { date: string; rate: number }[];
  trendDelta?: number | null;
  rangeDays?: number;
  byDepartment: { department: string; hallucinated: number; suspicious: number; verified: number }[];
  integrityDistribution: { range: string; count: number }[];
  topUsers: { rank: number; name: string; email: string; department: string; documentCount: number; avgIntegrity: number }[];
}

// ─── Pagination ───────────────────────────────────────────────────────────

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  pageSize: number;
  totalPages: number;
}

export interface AdminFilters {
  search?: string;
  role?: UserRole | 'all';
  status?: UserStatus | 'all';
  page?: number;
  pageSize?: number;
}

export interface DocumentFilters {
  search?: string;
  status?: 'COMPLETED' | 'PROCESSING' | 'FAILED' | 'all';
  ownerId?: string;
  dateFrom?: string;
  dateTo?: string;
  integrityMin?: number;
  integrityMax?: number;
  page?: number;
  pageSize?: number;
}
