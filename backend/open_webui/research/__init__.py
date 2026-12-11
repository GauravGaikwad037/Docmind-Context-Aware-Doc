"""
DocMind Research Innovation Foundation Module.

This package provides foundational data structures, types, and configuration
for DocMind's research innovation extensions (Adaptive Retrieval, Claim Extraction,
Evidence Verification, Conflict Detection, and Evidence Graphs).

In Step 1, all research features are disabled by default to strictly preserve
and freeze the validated RAG baseline.
"""

from open_webui.research.config import (
    ResearchConfig,
    get_research_config,
    RESEARCH_FEATURES_ENABLED,
    ADAPTIVE_RETRIEVAL_ENABLED,
    CLAIM_VERIFICATION_ENABLED,
    CONFLICT_DETECTION_ENABLED,
    RESEARCH_MODE_ENABLED,
)
from open_webui.research.types import (
    ResearchQuery,
    EvidenceItem,
    Claim,
    VerificationResult,
    EvidenceRelationship,
    RetrievalDecision,
)

__all__ = [
    "ResearchConfig",
    "get_research_config",
    "RESEARCH_FEATURES_ENABLED",
    "ADAPTIVE_RETRIEVAL_ENABLED",
    "CLAIM_VERIFICATION_ENABLED",
    "CONFLICT_DETECTION_ENABLED",
    "RESEARCH_MODE_ENABLED",
    "ResearchQuery",
    "EvidenceItem",
    "Claim",
    "VerificationResult",
    "EvidenceRelationship",
    "RetrievalDecision",
]
