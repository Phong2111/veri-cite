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
    nliLabel: Optional[str] = None  # entailment | neutral | contradiction
    confidence: float = 0.0

    # Human explanations
    explanation: str = ""
    claimSentence: str = ""
    sourceAbstract: Optional[str] = None
    searchAttempts: Optional[List[SearchAttemptResponse]] = None
    decisionRule: Optional[str] = None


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


class SettingsResponse(BaseModel):
    """Maps to frontend `AnalysisSettings` type."""

    citationStyle: str = "APA"
    similarityThreshold: float = 0.50
    notifyOnComplete: bool = True
    emailNotification: bool = False


class UserResponse(BaseModel):
    """Maps to frontend `User` type."""

    id: str
    name: str
    email: str
    avatar: Optional[str] = None
    role: str = "lecturer"
    department: str = "Faculty of IT"


class UploadResponse(BaseModel):
    """Response for upload endpoint — returned immediately after analysis completes."""

    report_id: str
    filename: str
    status: str = "COMPLETED"
    total_citations: int
    integrity_score: float
    message: str = "Analysis completed successfully"
