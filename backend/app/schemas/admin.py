"""
Pydantic schemas for Admin Panel endpoints.
Matches TypeScript types in frontend/src/types/admin.ts.
"""

from typing import Any, Dict, Generic, List, Optional, TypeVar
from pydantic import BaseModel, Field

T = TypeVar("T")


class UserOwner(BaseModel):
    id: str
    name: str
    email: str
    avatar: Optional[str] = None


class AdminUser(BaseModel):
    id: str
    name: str
    email: str
    avatar: Optional[str] = None
    role: str
    department: str
    status: str
    lastLogin: Optional[str] = None
    createdAt: str
    documentCount: int = 0


class CreateUserPayload(BaseModel):
    name: str
    email: str
    password: str
    role: str = "lecturer"
    department: str = "Faculty of Information Technology"


class UpdateUserPayload(BaseModel):
    name: Optional[str] = None
    department: Optional[str] = None
    role: Optional[str] = None
    status: Optional[str] = None


class AdminDocumentItem(BaseModel):
    id: str
    filename: str
    fileSize: str
    uploadDate: str
    createdAt: Optional[str] = None
    status: str
    totalCitations: int = 0
    verified: int = 0
    suspicious: int = 0
    hallucinated: int = 0
    integrityScore: int = 0
    owner: Optional[UserOwner] = None


class AuditLogItem(BaseModel):
    id: str
    userId: Optional[str] = None
    userName: Optional[str] = None
    action: str
    targetType: Optional[str] = None
    targetId: Optional[str] = None
    targetLabel: Optional[str] = None
    detail: Optional[str] = None
    ip: Optional[str] = None
    createdAt: str


class AdminUserDetail(AdminUser):
    stats: Dict[str, Any]
    documents: List[AdminDocumentItem] = []
    auditLogs: List[AuditLogItem] = []


class CitationOverrideItem(BaseModel):
    id: str
    citationId: str
    documentId: str
    documentFilename: str
    originalStatus: str
    newStatus: str
    reason: str
    reviewerId: str
    reviewerName: str
    createdAt: str


class CitationOverridePayload(BaseModel):
    newStatus: str
    reason: str


class FlaggedCitationItem(BaseModel):
    id: str
    citationText: str
    status: str
    confidence: float
    documentId: str
    documentFilename: str
    owner: Dict[str, str]
    flagged: bool = False
    override: Optional[CitationOverrideItem] = None
    createdAt: str


class BackgroundJobItem(BaseModel):
    id: str
    type: str = "document_analysis"
    documentId: Optional[str] = None
    documentFilename: Optional[str] = None
    status: str  # pending | processing | completed | failed | cancelled
    progress: int = 0
    startedAt: str
    completedAt: Optional[str] = None
    durationMs: Optional[int] = None
    errorMessage: Optional[str] = None
    step: Optional[str] = None
    message: Optional[str] = None


class ModuleHealthItem(BaseModel):
    name: str
    displayName: str
    status: str  # healthy | degraded | offline
    latencyMs: Optional[int] = None
    modelLoaded: Optional[bool] = None
    lastCheck: str


class ExternalSourceHealthItem(BaseModel):
    name: str
    displayName: str
    status: str  # healthy | degraded | offline
    cacheSize: Optional[int] = None
    lastPing: str
    responseTimeMs: Optional[int] = None


class PipelineStatusResponse(BaseModel):
    modules: List[ModuleHealthItem]
    externalSources: List[ExternalSourceHealthItem]
    activeJobs: int
    jobs: List[BackgroundJobItem]


class UploadPolicySettings(BaseModel):
    maxFileSizeMB: int = 50
    allowedFormats: List[str] = Field(default_factory=lambda: [".pdf"])


class AnalysisDefaultsSettings(BaseModel):
    similarityThreshold: float = 0.45
    citationStyle: str = "UNKNOWN"
    multilingualSimilarityThreshold: float = 0.42
    multilingualNliEnabled: bool = False


class NotificationsSettings(BaseModel):
    emailNotificationsEnabled: bool = True
    notifyOnComplete: bool = True


class SecuritySettings(BaseModel):
    allowPublicRegistration: bool = True
    jwtExpireMinutes: int = 1440


class IntegrationsSettings(BaseModel):
    openAlexMailto: str = ""
    semanticScholarApiKey: str = ""
    vnLocalEnabled: bool = True
    doajEnabled: bool = True
    coreApiKey: str = ""


class SystemSettingsResponse(BaseModel):
    uploadPolicy: UploadPolicySettings = Field(default_factory=UploadPolicySettings)
    analysisDefaults: AnalysisDefaultsSettings = Field(default_factory=AnalysisDefaultsSettings)
    notifications: NotificationsSettings = Field(default_factory=NotificationsSettings)
    security: SecuritySettings = Field(default_factory=SecuritySettings)
    integrations: IntegrationsSettings = Field(default_factory=IntegrationsSettings)
    # Chỉ đọc: server có cấu hình SMTP để gửi email thông báo hay không
    smtpConfigured: bool = False
    # Chỉ đọc: nguồn hiện hành của khóa API ("database" | "env" | "none")
    semanticScholarKeySource: str = "none"
    coreKeySource: str = "none"


class PaginatedResponse(BaseModel, Generic[T]):
    items: List[T]
    total: int
    page: int
    pageSize: int
    totalPages: int


class CitationBreakdown(BaseModel):
    verified: int = 0
    suspicious: int = 0
    hallucinated: int = 0
    unverifiable: int = 0


class UploadTrendPoint(BaseModel):
    date: str
    count: int


class SystemStatsResponse(BaseModel):
    totalUsers: int = 0
    totalDocuments: int = 0
    totalCitations: int = 0
    avgIntegrityScore: float = 0.0
    citationBreakdown: CitationBreakdown = Field(default_factory=CitationBreakdown)
    uploadTrend: List[UploadTrendPoint] = Field(default_factory=list)
    recentIssues: List[AdminDocumentItem] = Field(default_factory=list)


class HallucinationTrendPoint(BaseModel):
    date: str
    rate: float


class DepartmentBreakdown(BaseModel):
    department: str
    hallucinated: int = 0
    suspicious: int = 0
    verified: int = 0


class IntegrityDistributionBucket(BaseModel):
    range: str
    count: int


class TopUserItem(BaseModel):
    rank: int
    name: str
    email: str
    department: str
    documentCount: int
    avgIntegrity: float


class AnalyticsDataResponse(BaseModel):
    hallucinationTrend: List[HallucinationTrendPoint] = Field(default_factory=list)
    trendDelta: Optional[float] = None
    rangeDays: int = 30
    byDepartment: List[DepartmentBreakdown] = Field(default_factory=list)
    integrityDistribution: List[IntegrityDistributionBucket] = Field(default_factory=list)
    topUsers: List[TopUserItem] = Field(default_factory=list)
