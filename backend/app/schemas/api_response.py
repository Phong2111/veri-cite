"""
API Response schemas — cầu nối giữa backend report models và frontend TypeScript types.

Transforms DocumentVerificationReport → JSON shape matching frontend `AnalysisReport` type.
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


# ─── Frontend-matching response models ──────────────────────────────────────

class SearchAttemptResponse(BaseModel):
    source: str
    status: str  # 'FOUND' | 'NOT_FOUND'
    details: Optional[str] = None


class CitationResponse(BaseModel):
    """Maps to frontend `Citation` type."""

    id: str
    ref_id: str
    marker: str
    citationText: str
    authors: List[str] = Field(default_factory=list)
    primaryAuthor: Optional[str] = None
    displayAuthor: Optional[str] = "Unknown Author"
    matchedPrimaryAuthor: Optional[str] = None
    matchedAuthors: List[str] = Field(default_factory=list)
    authorMatched: Optional[bool] = None
    year: Optional[int] = None
    title: str
    venue: Optional[str] = None
    doi: Optional[str] = None
    url: Optional[str] = None
    status: str  # VERIFIED | SUSPICIOUS | HALLUCINATED | METADATA_MISMATCH | UNVERIFIABLE
    errorType: Optional[str] = None  # TYPE_1 | TYPE_2 | TYPE_3

    # Forensic verification metrics
    existenceVerified: bool = False
    apiSource: Optional[str] = None
    metadataSimilarity: Optional[float] = None
    semanticSimilarity: Optional[float] = None
    similarityThreshold: Optional[float] = None
    similarityHighThreshold: Optional[float] = None
    nliLabel: Optional[str] = None  # entailment | neutral | contradiction
    nliEntailmentProb: Optional[float] = None
    nliContradictionProb: Optional[float] = None
    contextStatus: Optional[str] = None
    languageWarning: Optional[str] = None
    confidence: float = 0.0

    # Human explanations
    explanation: str = ""
    claimSentence: str = ""
    sourceAbstract: Optional[str] = None
    searchAttempts: Optional[List[SearchAttemptResponse]] = None
    decisionRule: Optional[str] = None
    adminOverride: Optional[Dict[str, Any]] = None


class AnalysisReportResponse(BaseModel):
    """Maps to frontend `AnalysisReport` type."""

    id: str
    documentId: str
    filename: str
    fileSize: Optional[str] = None
    uploadDate: str
    status: str = "COMPLETED"  # COMPLETED | PROCESSING | FAILED
    totalCitations: int
    verified: int
    suspicious: int
    hallucinated: int
    metadataMismatch: Optional[int] = 0
    unverifiable: Optional[int] = 0
    unverified: Optional[int] = 0
    integrityScore: int  # 0-100
    citations: List[CitationResponse] = Field(default_factory=list)
    createdAt: str


class DocumentListItem(BaseModel):
    """Maps to frontend `DocumentItem` type."""

    id: str
    filename: str
    fileSize: str
    uploadDate: str
    status: str = "COMPLETED"
    totalCitations: int
    verified: int
    suspicious: int
    hallucinated: int
    integrityScore: int


class DocumentStatsResponse(BaseModel):
    """Aggregated statistics across all analyzed documents in DocumentStore."""

    totalDocuments: int = Field(default=0, validation_alias="total_documents")
    totalCitations: int = Field(default=0, validation_alias="total_citations")
    verified: int = 0
    suspicious: int = 0
    hallucinated: int = 0
    avgIntegrityScore: float = Field(default=0.0, validation_alias="avg_integrity_score")

    model_config = {"populate_by_name": True}


class SettingsResponse(BaseModel):
    """Maps to frontend `AnalysisSettings` type (persisted per-user + server policy context)."""

    citationStyle: str = "UNKNOWN"
    similarityThreshold: float = 0.45
    notifyOnComplete: bool = True
    emailNotification: bool = False
    language: str = "vi"
    # Read-only server policy & default metadata for honest UI rendering
    isCustomCitationStyle: bool = False
    isCustomSimilarityThreshold: bool = False
    systemDefaults: Dict[str, Any] = Field(default_factory=dict)
    maxFileSizeMB: int = 50
    adminNotifyOnComplete: bool = True
    adminEmailNotificationsEnabled: bool = True
    smtpConfigured: bool = False


class UserResponse(BaseModel):
    """Maps to frontend `User` type."""

    id: str
    name: str
    email: str
    avatar: Optional[str] = None
    role: str = "lecturer"
    department: str = "Faculty of IT"
    status: str = "active"
    last_login: Optional[str] = None
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None
    token_type: Optional[str] = "bearer"


class TokenResponse(BaseModel):
    """JWT Token response for login and registration."""

    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class UserInDB(BaseModel):
    """Internal user representation with hashed password."""

    id: str
    name: str
    email: str
    hashed_password: str
    avatar: Optional[str] = None
    role: str = "lecturer"
    department: str = "Faculty of Information Technology"
    status: str = "active"
    last_login: Optional[str] = None
    created_at: Optional[str] = None

    def to_response(
        self,
        access_token: Optional[str] = None,
        refresh_token: Optional[str] = None,
    ) -> UserResponse:
        return UserResponse(
            id=self.id,
            name=self.name,
            email=self.email,
            avatar=self.avatar,
            role=self.role,
            department=self.department,
            status=self.status,
            last_login=self.last_login,
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer" if access_token else None,
        )



class UploadResponse(BaseModel):
    """Response for upload endpoint — returned immediately after analysis completes."""

    report_id: str
    filename: str
    status: str = "COMPLETED"
    total_citations: int
    integrity_score: float
    message: str = "Analysis completed successfully"
