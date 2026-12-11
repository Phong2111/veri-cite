export type CitationStatus =
  | 'VERIFIED'
  | 'SUSPICIOUS'
  | 'HALLUCINATED'
  | 'METADATA_MISMATCH'
  | 'UNVERIFIABLE'
  | 'UNVERIFIED';

export type CitationStyle = 'APA' | 'IEEE' | 'UNKNOWN';

export type ErrorType = 'TYPE_1' | 'TYPE_2' | 'TYPE_3'; // TYPE_1: Fabricated, TYPE_2: Metadata, TYPE_3: Context

export type APISource = 'crossref' | 'semantic_scholar' | 'openalex' | 'arxiv';

export type DocumentStatus = 'COMPLETED' | 'PROCESSING' | 'FAILED';

export interface ReferenceEntry {
  ref_id: string;
  raw_text: string;
  style?: CitationStyle;
  authors: string[];
  year?: number;
  title?: string;
  venue?: string;
  volume?: string;
  issue?: string;
  pages?: string;
  doi?: string;
  url?: string;
}

export interface InTextCitation {
  citation_id: string;
  marker: string;
  claim_sentence: string;
  page_number?: number;
  matched_ref_id?: string;
  confidence?: number;
}

export interface SearchAttempt {
  source: string;
  status: 'FOUND' | 'NOT_FOUND' | 'API_ERROR';
  details?: string;
}

export interface CitationAdminOverride {
  id: string;
  originalStatus: string;
  newStatus: string;
  reason: string;
  reviewerId: string;
  reviewerName: string;
  createdAt: string;
}

export interface Citation {
  id: string;
  ref_id: string;
  marker: string; // e.g. [1] or (Vaswani et al., 2017)
  citationText: string;
  authors: string[];
  primaryAuthor?: string; // Tác giả đầu tiên của reference
  displayAuthor?: string; // Tác giả hiển thị rút gọn (kèm fallback)
  matchedPrimaryAuthor?: string; // Tác giả đầu tiên của paper tìm được trong CSDL
  matchedAuthors?: string[];
  authorMatched?: boolean | null; // Kết quả đối soát tác giả chuẩn từ backend FuzzyMatcher
  year?: number;
  title: string;
  venue?: string;
  doi?: string;
  url?: string;
  status: CitationStatus;
  errorType?: ErrorType;

  // Forensic verification metrics
  existenceVerified: boolean;
  apiSource?: string;
  metadataSimilarity?: number; // 0.0 - 1.0 (e.g. 0.92)
  semanticSimilarity?: number; // 0.0 - 1.0 (e.g. 0.43)
  similarityThreshold?: number; // e.g. 0.45 from backend settings
  similarityHighThreshold?: number; // e.g. 0.65 from backend settings
  nliLabel?: 'entailment' | 'neutral' | 'contradiction';
  nliEntailmentProb?: number; // 0.0 - 1.0
  nliContradictionProb?: number; // 0.0 - 1.0
  contextStatus?: string; // e.g. UNVERIFIABLE_NO_ABSTRACT | VERIFIED | CONTRADICTION
  languageWarning?: string;
  confidence: number;

  // Human explanations
  explanation: string;
  claimSentence: string;
  sourceAbstract?: string;
  searchAttempts?: SearchAttempt[];
  decisionRule?: string;
  adminOverride?: CitationAdminOverride | null;
}

export interface AnalysisReport {
  id: string;
  documentId: string;
  filename: string;
  fileSize?: string;
  uploadDate: string;
  status: DocumentStatus;
  totalCitations: number;
  verified: number;
  suspicious: number;
  hallucinated: number;
  metadataMismatch?: number;
  unverifiable?: number;
  unverified?: number;
  integrityScore: number; // 0 - 100
  citations: Citation[];
  createdAt: string;
}

export interface DocumentItem {
  id: string;
  filename: string;
  fileSize: string;
  uploadDate: string;
  status: DocumentStatus;
  totalCitations: number;
  verified: number;
  suspicious: number;
  hallucinated: number;
  integrityScore: number;
}

export interface DocumentStats {
  totalDocuments: number;
  totalCitations: number;
  verified: number;
  suspicious: number;
  hallucinated: number;
  avgIntegrityScore?: number;
}

export interface User {
  id: string;
  name: string;
  email: string;
  avatar?: string;
  role: string;
  department: string;
}

export interface AnalysisSettings {
  citationStyle: CitationStyle;
  similarityThreshold: number; // e.g. 0.45
  notifyOnComplete: boolean;
  emailNotification: boolean;
  language?: 'vi' | 'en';
  isCustomCitationStyle?: boolean;
  isCustomSimilarityThreshold?: boolean;
  systemDefaults?: {
    citationStyle: CitationStyle;
    similarityThreshold: number;
    multilingualSimilarityThreshold?: number;
  };
  maxFileSizeMB?: number;
  adminNotifyOnComplete?: boolean;
  adminEmailNotificationsEnabled?: boolean;
  smtpConfigured?: boolean;
}

export interface NotificationItem {
  id: string;
  userId: string;
  type: string;
  title: string;
  message: string;
  documentId?: string | null;
  isRead: boolean;
  createdAt: string;
}

export interface NotificationListResponse {
  items: NotificationItem[];
  unreadCount: number;
}

export type AnalysisStepId = 'extract' | 'verify' | 'compare' | 'report';

export interface AnalysisStep {
  id: AnalysisStepId;
  label: string;
  description: string;
  status: 'pending' | 'active' | 'completed' | 'failed';
}
