"""
DocMind Research Innovation Configuration.

Controls feature flags for DocMind's research innovation layer.
All features default to disabled (False) to strictly preserve the
experimental and operational RAG baseline.
"""

from __future__ import annotations

import os
from pydantic import BaseModel, Field


# Global default feature flags (all strictly OFF for baseline freeze)
RESEARCH_FEATURES_ENABLED: bool = os.getenv("DOCMIND_RESEARCH_FEATURES_ENABLED", "false").lower() == "true"
ADAPTIVE_RETRIEVAL_ENABLED: bool = os.getenv("DOCMIND_ADAPTIVE_RETRIEVAL_ENABLED", "false").lower() == "true"
CLAIM_VERIFICATION_ENABLED: bool = os.getenv("DOCMIND_CLAIM_VERIFICATION_ENABLED", "false").lower() == "true"
CONFLICT_DETECTION_ENABLED: bool = os.getenv("DOCMIND_CONFLICT_DETECTION_ENABLED", "false").lower() == "true"
RESEARCH_MODE_ENABLED: bool = os.getenv("DOCMIND_RESEARCH_MODE_ENABLED", "false").lower() == "true"


class ResearchConfig(BaseModel):
    """
    Configuration model for DocMind research innovation extensions.
    """
    research_features_enabled: bool = Field(
        default=False,
        description="Master toggle for all research innovation features."
    )
    adaptive_retrieval_enabled: bool = Field(
        default=False,
        description="Toggle for adaptive dynamic retrieval depth."
    )
    claim_verification_enabled: bool = Field(
        default=False,
        description="Toggle for claim extraction and verification pipeline."
    )
    conflict_detection_enabled: bool = Field(
        default=False,
        description="Toggle for cross-document conflict and contradiction detection."
    )
    research_mode_enabled: bool = Field(
        default=False,
        description="Toggle for autonomous multi-hop research mode."
    )


def get_research_config() -> ResearchConfig:
    """
    Load current research configuration from environment variables.
    """
    return ResearchConfig(
        research_features_enabled=os.getenv("DOCMIND_RESEARCH_FEATURES_ENABLED", "false").lower() == "true",
        adaptive_retrieval_enabled=os.getenv("DOCMIND_ADAPTIVE_RETRIEVAL_ENABLED", "false").lower() == "true",
        claim_verification_enabled=os.getenv("DOCMIND_CLAIM_VERIFICATION_ENABLED", "false").lower() == "true",
        conflict_detection_enabled=os.getenv("DOCMIND_CONFLICT_DETECTION_ENABLED", "false").lower() == "true",
        research_mode_enabled=os.getenv("DOCMIND_RESEARCH_MODE_ENABLED", "false").lower() == "true",
    )
