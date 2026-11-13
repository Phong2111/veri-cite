"""Tầng 2: Link & Existence Validator — xác minh sự tồn tại nguồn tài liệu."""

from backend.app.modules.validator.base import (
    AcademicAPIClient,
    ExternalPaperRecord,
    LookupAttempt,
)
from backend.app.modules.validator.crossref_client import CrossRefClient
from backend.app.modules.validator.semantic_scholar import SemanticScholarClient
from backend.app.modules.validator.openalex_client import OpenAlexClient
from backend.app.modules.validator.vn_local_client import VNLocalClient
from backend.app.modules.validator.doaj_client import DOAJClient
from backend.app.modules.validator.core_client import COREClient
from backend.app.modules.validator.oai_pmh_harvester import OAIPMHHarvester
from backend.app.modules.validator.fuzzy_matcher import (
    FuzzyMatcher,
    MatchResult,
    MetadataComparisonResult,
)
from backend.app.modules.validator.verification_service import (
    VerificationService,
    VerificationResult,
)

__all__ = [
    "AcademicAPIClient",
    "ExternalPaperRecord",
    "LookupAttempt",
    "CrossRefClient",
    "SemanticScholarClient",
    "OpenAlexClient",
    "VNLocalClient",
    "DOAJClient",
    "COREClient",
    "OAIPMHHarvester",
    "FuzzyMatcher",
    "MatchResult",
    "MetadataComparisonResult",
    "VerificationService",
    "VerificationResult",
]
