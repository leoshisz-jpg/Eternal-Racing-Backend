"""Pydantic schemas for horse-related API endpoints."""

from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Gene / Allele schemas
# ---------------------------------------------------------------------------

class AlleleSchema(BaseModel):
    """Single allele value: 'D' (dominant) or 'd' (recessive)."""
    value: str = Field(..., pattern=r"^[Dd]$", description="'D' for dominant, 'd' for recessive")


class GeneSchema(BaseModel):
    """A diploid gene locus with two alleles."""
    allele_a: str = Field(..., pattern=r"^[Dd]$")
    allele_b: str = Field(..., pattern=r"^[Dd]$")
    genotype: Optional[str] = Field(None, description="Canonical genotype string, e.g. 'Dd'")


# ---------------------------------------------------------------------------
# Horse schemas
# ---------------------------------------------------------------------------

class HorseCreateRequest(BaseModel):
    """Request body to create a new horse (random genetics)."""
    name: str = Field(..., min_length=1, max_length=50, description="Horse display name")


class HorseResponse(BaseModel):
    """Full horse details returned by the API."""
    name: str
    coat_color: str
    speed: float
    stamina: float
    base_color_gene: GeneSchema
    dilution_gene: GeneSchema
    speed_genes: List[GeneSchema]
    stamina_genes: List[GeneSchema]


class BreedRequest(BaseModel):
    """Request body for breeding two horses."""
    sire_name: str = Field(..., min_length=1, description="Father horse name")
    dam_name: str = Field(..., min_length=1, description="Mother horse name")
    offspring_name: str = Field(..., min_length=1, max_length=50, description="Offspring display name")


class BreedResponse(BaseModel):
    """Response containing both parents and the offspring."""
    sire: HorseResponse
    dam: HorseResponse
    offspring: HorseResponse
