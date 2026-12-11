"""
DocMind Core Research Data Structures & Types.

Defines foundational schema models for DocMind's research innovation extensions,
including query analysis, adaptive retrieval decisions, evidence evaluation,
claims, evidence relationships, and verification results.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional
from uuid import uuid4
from pydantic import BaseModel, Field


class EvidenceItem(BaseModel):
    """
    Represents an isolated passage or snippet retrieved from ingested documents
    with attribution metadata and relevance metrics.
    """
    document_id: Optional[str] = Field(
        default=None,
        description="Unique identifier of the source file or document."
    )
    document_name: Optional[str] = Field(
        default=None,
        description="Filename or human-readable title of the source document."
    )
    page: Optional[int] = Field(
        default=None,
        description="1-based page number where the passage originates, if applicable."
    )
    passage: str = Field(
        ...,
        description="The verbatim textual chunk or passage content."
    )
    source_metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional chunk or collection metadata (e.g. collection_name, hash, mime)."
    )
    retrieval_score: Optional[float] = Field(
        default=None,
        description="Distance, similarity score, or cross-encoder rank if provided by retriever."
    )


class ResearchQuery(BaseModel):
    """
    Represents an incoming analytical or research question along with contextual metadata.
    """
    query_id: str = Field(
        default_factory=lambda: str(uuid4()),
        description="Unique identifier for the research query."
    )
    text: str = Field(
        ...,
        description="The natural language query string."
    )
    context: Dict[str, Any] = Field(
        default_factory=dict,
        description="Contextual conversation parameters, target collections, or document filters."
    )
    created_at: Optional[str] = Field(
        default=None,
        description="ISO 8601 timestamp when query was created."
    )


class Claim(BaseModel):
    """
    Represents an extracted factual statement or assertion derived from evidence or model responses.
    """
    claim_id: str = Field(
        default_factory=lambda: str(uuid4()),
        description="Unique identifier for the claim."
    )
    text: str = Field(
        ...,
        description="The standalone textual proposition or assertion."
    )
    evidence_ids: List[str] = Field(
        default_factory=list,
        description="List of associated EvidenceItem IDs or hashes."
    )
    status: str = Field(
        default="unverified",
        description="Status of claim verification: 'unverified', 'verified', 'contradicted', or 'uncertain'."
    )


class VerificationResult(BaseModel):
    """
    Encapsulates the grounded evaluation result for a specific claim or statement.
    """
    claim_id: Optional[str] = Field(
        default=None,
        description="Identifier of the claim being verified."
    )
    status: str = Field(
        default="unverified",
        description="Verification outcome: 'verified', 'refuted', 'inconclusive', or 'unverified'."
    )
    supporting_evidence: List[EvidenceItem] = Field(
        default_factory=list,
        description="Evidence items directly confirming or corroborating the statement."
    )
    contradicting_evidence: List[EvidenceItem] = Field(
        default_factory=list,
        description="Evidence items refuting, conflicting with, or contradicting the statement."
    )
    confidence_score: Optional[float] = Field(
        default=None,
        description="Confidence score in range [0.0, 1.0] for the verification decision."
    )
    explanation: Optional[str] = Field(
        default=None,
        description="Deterministic or model-generated justification for the verification decision."
    )


class EvidenceRelationship(BaseModel):
    """
    Represents a directed or semantic relation between two pieces of retrieved evidence.
    Forms the primitive edge for future Evidence Graph construction.
    """
    source_evidence_id: str = Field(
        ...,
        description="Source evidence node identifier."
    )
    target_evidence_id: str = Field(
        ...,
        description="Target evidence node identifier."
    )
    relation_type: str = Field(
        default="neutral",
        description="Relationship type: 'supports', 'contradicts', 'supplements', 'duplicate', or 'neutral'."
    )
    description: Optional[str] = Field(
        default=None,
        description="Explanation or context of the relationship."
    )


class RetrievalDecision(BaseModel):
    """
    Represents a dynamic retrieval decision regarding depth, sufficiency, or multi-hop requirements.
    """
    requested_k: int = Field(
        default=4,
        description="Target Top-K passages requested by query planner or user baseline."
    )
    actual_k: int = Field(
        default=4,
        description="Actual number of passages retrieved and retained."
    )
    reason: str = Field(
        default="baseline_fixed_k",
        description="Rationale for the retrieval decision (e.g., 'baseline_fixed_k', 'low_density_expansion')."
    )
    sufficient: bool = Field(
        default=True,
        description="Whether the retrieved evidence satisfies the information need without further query expansion."
    )
