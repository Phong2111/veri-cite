import {
  AdminUser,
  AdminDocumentItem,
  FlaggedCitation,
  BackgroundJob,
  ModuleHealth,
  ExternalSourceHealth,
  SystemStats,
  AuditLog,
  AnalyticsData,
  SystemSettings,
} from '../types/admin';

// ─── Users ────────────────────────────────────────────────────────────────

export const mockAdminUsers: AdminUser[] = [
  {
    id: 'usr-1',
    name: 'Phong Vo',
    email: 'phong.vo@university.edu',
    avatar: 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=150&auto=format&fit=crop&q=80',
    role: 'admin',
    department: 'Faculty of Information Technology',
    status: 'active',
    lastLogin: '2026-10-15T11:20:00Z',
    createdAt: '2025-08-01T00:00:00Z',
    documentCount: 12,
  },
  {
    id: 'usr-2',
    name: 'Minh Tran',
    email: 'minh.tran@university.edu',
    avatar: 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150&auto=format&fit=crop&q=80',
    role: 'lecturer',
    department: 'Faculty of Information Technology',
    status: 'active',
    lastLogin: '2026-10-14T09:00:00Z',
    createdAt: '2025-09-01T00:00:00Z',
    documentCount: 8,
  },
  {
    id: 'usr-3',
    name: 'Linh Nguyen',
    email: 'linh.nguyen@university.edu',
    avatar: 'https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=150&auto=format&fit=crop&q=80',
    role: 'student',
    department: 'Faculty of Computer Science',
    status: 'active',
    lastLogin: '2026-10-13T14:30:00Z',
    createdAt: '2025-09-15T00:00:00Z',
    documentCount: 5,
  },
  {
    id: 'usr-4',
    name: 'Huy Pham',
    email: 'huy.pham@university.edu',
    avatar: 'https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=150&auto=format&fit=crop&q=80',
    role: 'student',
    department: 'Faculty of Mathematics',
    status: 'locked',
    lastLogin: '2026-09-20T08:00:00Z',
    createdAt: '2025-10-01T00:00:00Z',
    documentCount: 2,
  },
  {
    id: 'usr-5',
    name: 'Thu Le',
    email: 'thu.le@university.edu',
    avatar: 'https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=150&auto=format&fit=crop&q=80',
    role: 'lecturer',
    department: 'Faculty of Physics',
    status: 'active',
    lastLogin: '2026-10-10T16:00:00Z',
    createdAt: '2025-08-15T00:00:00Z',
    documentCount: 15,
  },
  {
    id: 'usr-6',
    name: 'An Bui',
    email: 'an.bui@university.edu',
    role: 'student',
    department: 'Faculty of Computer Science',
    status: 'active',
    lastLogin: '2026-10-12T10:00:00Z',
    createdAt: '2026-01-10T00:00:00Z',
    documentCount: 3,
  },
];

// ─── Documents ────────────────────────────────────────────────────────────

export const mockAdminDocuments: AdminDocumentItem[] = [
  {
    id: 'doc-1',
    filename: 'AI_Education_Ethics_and_Impact.pdf',
    fileSize: '2.4 MB',
    uploadDate: '2026-09-16T08:30:00Z',
    status: 'COMPLETED',
    totalCitations: 22,
    verified: 17,
    suspicious: 4,
    hallucinated: 1,
    integrityScore: 84,
    owner: { id: 'usr-1', name: 'Phong Vo', email: 'phong.vo@university.edu', avatar: 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=150&auto=format&fit=crop&q=80' },
  },
  {
    id: 'doc-2',
    filename: 'Quantum_Computing_Architecture_Review.pdf',
    fileSize: '1.8 MB',
    uploadDate: '2026-09-14T10:00:00Z',
    status: 'COMPLETED',
    totalCitations: 18,
    verified: 16,
    suspicious: 2,
    hallucinated: 0,
    integrityScore: 92,
    owner: { id: 'usr-2', name: 'Minh Tran', email: 'minh.tran@university.edu', avatar: 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=150&auto=format&fit=crop&q=80' },
  },
  {
    id: 'doc-3',
    filename: 'Autonomous_Vehicles_Decision_Safety.pdf',
    fileSize: '3.1 MB',
    uploadDate: '2026-09-10T09:00:00Z',
    status: 'COMPLETED',
    totalCitations: 24,
    verified: 15,
    suspicious: 6,
    hallucinated: 3,
    integrityScore: 68,
    owner: { id: 'usr-3', name: 'Linh Nguyen', email: 'linh.nguyen@university.edu', avatar: 'https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=150&auto=format&fit=crop&q=80' },
  },
  {
    id: 'doc-4',
    filename: 'Climate_Change_Models_2026.pdf',
    fileSize: '4.2 MB',
    uploadDate: '2026-10-01T14:00:00Z',
    status: 'COMPLETED',
    totalCitations: 31,
    verified: 20,
    suspicious: 8,
    hallucinated: 3,
    integrityScore: 72,
    owner: { id: 'usr-5', name: 'Thu Le', email: 'thu.le@university.edu' },
  },
  {
    id: 'doc-5',
    filename: 'Neural_Networks_Interpretability.pdf',
    fileSize: '1.2 MB',
    uploadDate: '2026-10-05T11:00:00Z',
    status: 'PROCESSING',
    totalCitations: 0,
    verified: 0,
    suspicious: 0,
    hallucinated: 0,
    integrityScore: 0,
    owner: { id: 'usr-2', name: 'Minh Tran', email: 'minh.tran@university.edu' },
  },
  {
    id: 'doc-6',
    filename: 'Orphaned_Research_Paper.pdf',
    fileSize: '0.9 MB',
    uploadDate: '2026-08-20T08:00:00Z',
    status: 'COMPLETED',
    totalCitations: 10,
    verified: 5,
    suspicious: 4,
    hallucinated: 1,
    integrityScore: 58,
    owner: undefined, // orphan document
  },
  {
    id: 'doc-7',
    filename: 'Blockchain_Healthcare_Privacy.pdf',
    fileSize: '2.0 MB',
    uploadDate: '2026-10-08T09:30:00Z',
    status: 'FAILED',
    totalCitations: 0,
    verified: 0,
    suspicious: 0,
    hallucinated: 0,
    integrityScore: 0,
    owner: { id: 'usr-4', name: 'Huy Pham', email: 'huy.pham@university.edu' },
  },
];

// ─── Flagged Citations ────────────────────────────────────────────────────

export const mockFlaggedCitations: FlaggedCitation[] = [
  {
    id: 'fcit-1',
    citationText: 'LeCun, Y., Bengio, Y., & Hinton, G. (2015). Deep learning transforms autonomous systems with near-human precision. Nature, 521, 436–444.',
    status: 'HALLUCINATED',
    confidence: 0.91,
    documentId: 'doc-3',
    documentFilename: 'Autonomous_Vehicles_Decision_Safety.pdf',
    owner: { id: 'usr-3', name: 'Linh Nguyen' },
    flagged: false,
    createdAt: '2026-09-10T09:05:00Z',
  },
  {
    id: 'fcit-2',
    citationText: 'Vaswani, A., et al. (2017). Attention mechanisms are superior to all recurrent approaches in every benchmark. NeurIPS 2017.',
    status: 'SUSPICIOUS',
    confidence: 0.73,
    documentId: 'doc-1',
    documentFilename: 'AI_Education_Ethics_and_Impact.pdf',
    owner: { id: 'usr-1', name: 'Phong Vo' },
    flagged: true,
    createdAt: '2026-09-16T08:35:00Z',
  },
  {
    id: 'fcit-3',
    citationText: 'Silver, D., et al. (2016). Mastering the game of Go with deep neural networks and tree search. Nature, 529, 484–489.',
    status: 'SUSPICIOUS',
    confidence: 0.62,
    documentId: 'doc-4',
    documentFilename: 'Climate_Change_Models_2026.pdf',
    owner: { id: 'usr-5', name: 'Thu Le' },
    flagged: false,
    createdAt: '2026-10-01T14:10:00Z',
  },
];

// ─── Pipeline ─────────────────────────────────────────────────────────────

export const mockModuleHealth: ModuleHealth[] = [
  { name: 'parser', displayName: 'PDF Parser', status: 'healthy', latencyMs: 42, modelLoaded: true, lastCheck: '2026-10-15T18:29:00Z' },
  { name: 'validator', displayName: 'Reference Validator', status: 'healthy', latencyMs: 120, modelLoaded: true, lastCheck: '2026-10-15T18:29:00Z' },
  { name: 'neuro_checker', displayName: 'Neuro Checker', status: 'degraded', latencyMs: 890, modelLoaded: true, lastCheck: '2026-10-15T18:29:00Z' },
  { name: 'decision_engine', displayName: 'Decision Engine', status: 'healthy', latencyMs: 55, modelLoaded: true, lastCheck: '2026-10-15T18:29:00Z' },
];

export const mockExternalSources: ExternalSourceHealth[] = [
  { name: 'crossref', displayName: 'CrossRef', status: 'healthy', cacheSize: 1420, lastPing: '2026-10-15T18:28:00Z', responseTimeMs: 210 },
  { name: 'openalex', displayName: 'OpenAlex', status: 'healthy', cacheSize: 980, lastPing: '2026-10-15T18:28:00Z', responseTimeMs: 180 },
  { name: 'semantic_scholar', displayName: 'Semantic Scholar', status: 'offline', cacheSize: 0, lastPing: '2026-10-15T17:45:00Z', responseTimeMs: 0 },
];

export const mockJobs: BackgroundJob[] = [
  {
    id: 'job-001',
    type: 'ANALYSIS',
    documentId: 'doc-5',
    documentFilename: 'Neural_Networks_Interpretability.pdf',
    status: 'running',
    progress: 62,
    startedAt: '2026-10-15T18:25:00Z',
  },
  {
    id: 'job-002',
    type: 'ANALYSIS',
    documentId: 'doc-1',
    documentFilename: 'AI_Education_Ethics_and_Impact.pdf',
    status: 'completed',
    progress: 100,
    startedAt: '2026-10-15T08:28:00Z',
    completedAt: '2026-10-15T08:30:45Z',
    durationMs: 165000,
  },
  {
    id: 'job-003',
    type: 'ANALYSIS',
    documentId: 'doc-7',
    documentFilename: 'Blockchain_Healthcare_Privacy.pdf',
    status: 'failed',
    progress: 34,
    startedAt: '2026-10-15T09:10:00Z',
    completedAt: '2026-10-15T09:11:30Z',
    durationMs: 90000,
    errorMessage: 'PDF parser error: encrypted document cannot be processed',
  },
];

// ─── System Stats ─────────────────────────────────────────────────────────

export const mockSystemStats: SystemStats = {
  totalUsers: 6,
  totalDocuments: 7,
  totalCitations: 105,
  avgIntegrityScore: 74.8,
  citationBreakdown: {
    verified: 73,
    suspicious: 24,
    hallucinated: 8,
    unverifiable: 0,
  },
  uploadTrend: [
    { date: 'Oct 09', count: 1 },
    { date: 'Oct 10', count: 0 },
    { date: 'Oct 11', count: 2 },
    { date: 'Oct 12', count: 1 },
    { date: 'Oct 13', count: 0 },
    { date: 'Oct 14', count: 1 },
    { date: 'Oct 15', count: 2 },
  ],
  recentIssues: [
    mockAdminDocuments[2], // 68 integrity
    mockAdminDocuments[5], // 58 integrity (orphan)
    mockAdminDocuments[3], // 72 integrity
  ],
};

// ─── Audit Logs ───────────────────────────────────────────────────────────

export const mockAuditLogs: AuditLog[] = [
  {
    id: 'log-1',
    userId: 'usr-1',
    userName: 'Phong Vo',
    action: 'LOGIN_SUCCESS',
    ip: '192.168.1.10',
    createdAt: '2026-10-15T11:20:00Z',
  },
  {
    id: 'log-2',
    userId: 'usr-1',
    userName: 'Phong Vo',
    action: 'UPLOAD_DOCUMENT',
    targetType: 'document',
    targetId: 'doc-1',
    targetLabel: 'AI_Education_Ethics_and_Impact.pdf',
    ip: '192.168.1.10',
    createdAt: '2026-09-16T08:30:00Z',
  },
  {
    id: 'log-3',
    userId: 'usr-1',
    userName: 'Phong Vo',
    action: 'LOCK_USER',
    targetType: 'user',
    targetId: 'usr-4',
    targetLabel: 'Huy Pham',
    detail: 'Account locked due to policy violation',
    ip: '192.168.1.10',
    createdAt: '2026-09-20T14:00:00Z',
  },
  {
    id: 'log-4',
    userId: 'usr-2',
    userName: 'Minh Tran',
    action: 'LOGIN_FAIL',
    ip: '10.0.0.5',
    createdAt: '2026-10-14T08:58:00Z',
  },
  {
    id: 'log-5',
    userId: 'usr-2',
    userName: 'Minh Tran',
    action: 'LOGIN_SUCCESS',
    ip: '10.0.0.5',
    createdAt: '2026-10-14T09:00:00Z',
  },
  {
    id: 'log-6',
    userId: 'usr-1',
    userName: 'Phong Vo',
    action: 'CITATION_OVERRIDE',
    targetType: 'citation',
    targetId: 'fcit-2',
    targetLabel: 'Vaswani et al. (2017)',
    detail: 'Marked as false positive — paper exists but claim is exaggerated',
    ip: '192.168.1.10',
    createdAt: '2026-10-13T15:30:00Z',
  },
  {
    id: 'log-7',
    userId: 'usr-1',
    userName: 'Phong Vo',
    action: 'CHANGE_SETTINGS',
    detail: 'Updated similarityThreshold from 0.45 to 0.50',
    ip: '192.168.1.10',
    createdAt: '2026-10-12T10:00:00Z',
  },
  {
    id: 'log-8',
    userId: 'usr-3',
    userName: 'Linh Nguyen',
    action: 'UPLOAD_DOCUMENT',
    targetType: 'document',
    targetId: 'doc-3',
    targetLabel: 'Autonomous_Vehicles_Decision_Safety.pdf',
    ip: '172.16.0.3',
    createdAt: '2026-09-10T09:00:00Z',
  },
];

// ─── Analytics ────────────────────────────────────────────────────────────

export const mockAnalyticsData: AnalyticsData = {
  hallucinationTrend: [
    { date: 'Aug', rate: 12.5 },
    { date: 'Sep', rate: 9.8 },
    { date: 'Oct', rate: 7.6 },
  ],
  byDepartment: [
    { department: 'Faculty of IT', hallucinated: 4, suspicious: 12, verified: 48 },
    { department: 'Faculty of CS', hallucinated: 3, suspicious: 8, verified: 22 },
    { department: 'Faculty of Physics', hallucinated: 1, suspicious: 4, verified: 18 },
    { department: 'Faculty of Math', hallucinated: 0, suspicious: 0, verified: 5 },
  ],
  integrityDistribution: [
    { range: '0–20', count: 0 },
    { range: '21–40', count: 0 },
    { range: '41–60', count: 1 },
    { range: '61–70', count: 1 },
    { range: '71–80', count: 2 },
    { range: '81–90', count: 2 },
    { range: '91–100', count: 1 },
  ],
  topUsers: [
    { rank: 1, name: 'Thu Le', email: 'thu.le@university.edu', department: 'Faculty of Physics', documentCount: 15, avgIntegrity: 79 },
    { rank: 2, name: 'Phong Vo', email: 'phong.vo@university.edu', department: 'Faculty of IT', documentCount: 12, avgIntegrity: 82 },
    { rank: 3, name: 'Minh Tran', email: 'minh.tran@university.edu', department: 'Faculty of IT', documentCount: 8, avgIntegrity: 91 },
    { rank: 4, name: 'Linh Nguyen', email: 'linh.nguyen@university.edu', department: 'Faculty of CS', documentCount: 5, avgIntegrity: 68 },
    { rank: 5, name: 'An Bui', email: 'an.bui@university.edu', department: 'Faculty of CS', documentCount: 3, avgIntegrity: 76 },
  ],
};

// ─── System Settings ──────────────────────────────────────────────────────

export const mockSystemSettings: SystemSettings = {
  uploadPolicy: {
    maxFileSizeMB: 20,
    allowedFormats: ['pdf'],
  },
  analysisDefaults: {
    similarityThreshold: 0.50,
    citationStyle: 'APA',
  },
  notifications: {
    emailNotificationsEnabled: false,
    notifyOnComplete: true,
  },
  security: {
    allowPublicRegistration: true,
    jwtExpireMinutes: 60,
  },
  integrations: {
    openAlexMailto: 'admin@university.edu',
    semanticScholarApiKey: 'sk-••••••••••••••••••••••••••••••••',
  },
};
