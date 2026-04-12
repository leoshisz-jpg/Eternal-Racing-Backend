"""FastAPI router for horse creation and breeding endpoints."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from core.horse_logic import Allele, Gene, Horse
from schemas.horse import (
    BreedRequest,
    BreedResponse,
    GeneSchema,
    HorseCreateRequest,
    HorseResponse,
)

router = APIRouter(prefix="/horses", tags=["horses"])

# In-memory horse registry (will be replaced by a DB later)
_horse_registry: dict[str, Horse] = {}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _gene_to_schema(gene: Gene) -> GeneSchema:
    return GeneSchema(
        allele_a=gene.allele_a.value,
        allele_b=gene.allele_b.value,
        genotype=gene.genotype_str(),
    )


def _horse_to_response(horse: Horse) -> HorseResponse:
    return HorseResponse(
        name=horse.name,
        coat_color=horse.coat_color.value,
        speed=horse.speed,
        stamina=horse.stamina,
        base_color_gene=_gene_to_schema(horse.base_color_gene),
        dilution_gene=_gene_to_schema(horse.dilution_gene),
        speed_genes=[_gene_to_schema(g) for g in horse.speed_genes],
        stamina_genes=[_gene_to_schema(g) for g in horse.stamina_genes],
    )


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.post("", response_model=HorseResponse, status_code=201)
def create_horse(req: HorseCreateRequest) -> HorseResponse:
    """Create a new horse with random genetics."""
    if req.name in _horse_registry:
        raise HTTPException(status_code=409, detail=f"Horse '{req.name}' already exists")
    horse = Horse(name=req.name)
    _horse_registry[horse.name] = horse
    return _horse_to_response(horse)


@router.get("", response_model=list[HorseResponse])
def list_horses() -> list[HorseResponse]:
    """List all registered horses."""
    return [_horse_to_response(h) for h in _horse_registry.values()]


@router.get("/{name}", response_model=HorseResponse)
def get_horse(name: str) -> HorseResponse:
    """Get a horse by name."""
    horse = _horse_registry.get(name)
    if horse is None:
        raise HTTPException(status_code=404, detail=f"Horse '{name}' not found")
    return _horse_to_response(horse)


@router.post("/breed", response_model=BreedResponse, status_code=201)
def breed_horses(req: BreedRequest) -> BreedResponse:
    """Breed two registered horses and produce an offspring."""
    sire = _horse_registry.get(req.sire_name)
    if sire is None:
        raise HTTPException(status_code=404, detail=f"Sire '{req.sire_name}' not found")

    dam = _horse_registry.get(req.dam_name)
    if dam is None:
        raise HTTPException(status_code=404, detail=f"Dam '{req.dam_name}' not found")

    if req.offspring_name in _horse_registry:
        raise HTTPException(status_code=409, detail=f"Horse '{req.offspring_name}' already exists")

    offspring = sire.breed(dam, req.offspring_name)
    _horse_registry[offspring.name] = offspring

    return BreedResponse(
        sire=_horse_to_response(sire),
        dam=_horse_to_response(dam),
        offspring=_horse_to_response(offspring),
    )


@router.delete("/{name}", status_code=204)
def delete_horse(name: str) -> None:
    """Remove a horse from the registry."""
    if name not in _horse_registry:
        raise HTTPException(status_code=404, detail=f"Horse '{name}' not found")
    del _horse_registry[name]
