"""
horse_logic.py - Horse genetics and breeding logic for Eternal Racing Backend.

Implements a Mendelian-inspired dominant/recessive gene crossover system
for horse coat color, running speed, and stamina.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from enum import Enum
from typing import Tuple


# ---------------------------------------------------------------------------
# Gene / Allele primitives
# ---------------------------------------------------------------------------

class Allele(Enum):
    """Represents a single allele that is either dominant or recessive."""
    DOMINANT = "D"
    RECESSIVE = "d"

    def is_dominant(self) -> bool:
        return self is Allele.DOMINANT

    def __repr__(self) -> str:
        return self.value


@dataclass(frozen=True)
class Gene:
    """A diploid gene locus consisting of two alleles (one from each parent).

    Phenotype follows classical dominance rules:
    - DD or Dd -> dominant trait expressed
    - dd       -> recessive trait expressed
    """
    allele_a: Allele
    allele_b: Allele

    # -- Convenience constructors ----------------------------------------

    @classmethod
    def homozygous_dominant(cls) -> "Gene":
        return cls(Allele.DOMINANT, Allele.DOMINANT)

    @classmethod
    def homozygous_recessive(cls) -> "Gene":
        return cls(Allele.RECESSIVE, Allele.RECESSIVE)

    @classmethod
    def heterozygous(cls) -> "Gene":
        return cls(Allele.DOMINANT, Allele.RECESSIVE)

    @classmethod
    def random(cls) -> "Gene":
        """Create a gene with two randomly chosen alleles."""
        return cls(
            random.choice(list(Allele)),
            random.choice(list(Allele)),
        )

    # -- Core logic -------------------------------------------------------

    def is_dominant_expressed(self) -> bool:
        """Return True when the dominant phenotype is expressed (DD or Dd)."""
        return self.allele_a.is_dominant() or self.allele_b.is_dominant()

    def pick_random_allele(self) -> Allele:
        """Simulate meiosis: randomly pass one allele to an offspring."""
        return random.choice([self.allele_a, self.allele_b])

    def genotype_str(self) -> str:
        """Return a canonical genotype string like 'Dd', 'DD', or 'dd'."""
        alleles = sorted(
            [self.allele_a, self.allele_b],
            key=lambda a: (0 if a.is_dominant() else 1),
        )
        return "".join(a.value for a in alleles)

    def __repr__(self) -> str:
        return f"Gene({self.genotype_str()})"


def crossover(parent_a_gene: Gene, parent_b_gene: Gene) -> Gene:
    """Perform a single-locus crossover between two parents.

    Each parent donates one random allele (simulating independent assortment).
    """
    return Gene(
        parent_a_gene.pick_random_allele(),
        parent_b_gene.pick_random_allele(),
    )


# ---------------------------------------------------------------------------
# Coat color mapping
# ---------------------------------------------------------------------------

class CoatColor(Enum):
    """Simplified coat color model driven by two gene loci.

    - base_color gene:  Dominant = dark (black/bay), Recessive = chestnut
    - dilution gene:    Dominant = no dilution,      Recessive = diluted (palomino/cremello)

    Phenotype truth table:
        base=D, dilute=D -> BLACK
        base=D, dilute=d -> BUCKSKIN (diluted dark)
        base=d, dilute=D -> CHESTNUT
        base=d, dilute=d -> PALOMINO (diluted chestnut)
    """
    BLACK = "black"
    BUCKSKIN = "buckskin"
    CHESTNUT = "chestnut"
    PALOMINO = "palomino"


def resolve_coat_color(base_color_gene: Gene, dilution_gene: Gene) -> CoatColor:
    """Determine the phenotypic coat color from two gene loci."""
    base_dominant = base_color_gene.is_dominant_expressed()
    dilute_dominant = dilution_gene.is_dominant_expressed()

    if base_dominant and dilute_dominant:
        return CoatColor.BLACK
    elif base_dominant and not dilute_dominant:
        return CoatColor.BUCKSKIN
    elif not base_dominant and dilute_dominant:
        return CoatColor.CHESTNUT
    else:
        return CoatColor.PALOMINO


# ---------------------------------------------------------------------------
# Quantitative trait helpers (speed / stamina)
# ---------------------------------------------------------------------------

# Configuration: per-gene contribution ranges for speed and stamina.
# Each gene locus contributes a value depending on dominant/recessive expression.
_SPEED_GENE_COUNT = 3
_STAMINA_GENE_COUNT = 3

_SPEED_DOMINANT_RANGE: Tuple[float, float] = (8.0, 12.0)
_SPEED_RECESSIVE_RANGE: Tuple[float, float] = (3.0, 7.0)

_STAMINA_DOMINANT_RANGE: Tuple[float, float] = (10.0, 15.0)
_STAMINA_RECESSIVE_RANGE: Tuple[float, float] = (4.0, 8.0)


def _quantitative_value(genes: list[Gene], dominant_range: Tuple[float, float],
                         recessive_range: Tuple[float, float]) -> float:
    """Sum contributions from multiple gene loci to produce a quantitative trait.

    Dominant-expressed loci sample from *dominant_range*; recessive from
    *recessive_range*.  The result is rounded to one decimal place.
    """
    total = 0.0
    for gene in genes:
        if gene.is_dominant_expressed():
            total += random.uniform(*dominant_range)
        else:
            total += random.uniform(*recessive_range)
    return round(total, 1)


# ---------------------------------------------------------------------------
# Horse class
# ---------------------------------------------------------------------------

@dataclass
class Horse:
    """A horse with genetically determined coat color, speed, and stamina.

    Attributes:
        name:              Display name.
        base_color_gene:   Controls dark vs. chestnut base coat.
        dilution_gene:     Controls coat dilution.
        speed_genes:       Polygenic genes contributing to running speed.
        stamina_genes:     Polygenic genes contributing to stamina/endurance.
        speed:             Resolved numeric speed value.
        stamina:           Resolved numeric stamina value.
        coat_color:        Resolved phenotypic coat color.
    """

    name: str

    # Coat color loci
    base_color_gene: Gene = field(default_factory=Gene.random)
    dilution_gene: Gene = field(default_factory=Gene.random)

    # Polygenic quantitative trait loci
    speed_genes: list[Gene] = field(
        default_factory=lambda: [Gene.random() for _ in range(_SPEED_GENE_COUNT)]
    )
    stamina_genes: list[Gene] = field(
        default_factory=lambda: [Gene.random() for _ in range(_STAMINA_GENE_COUNT)]
    )

    # Resolved phenotypic values (computed on init)
    speed: float = field(init=False)
    stamina: float = field(init=False)
    coat_color: CoatColor = field(init=False)

    def __post_init__(self) -> None:
        self.coat_color = resolve_coat_color(self.base_color_gene, self.dilution_gene)
        self.speed = _quantitative_value(
            self.speed_genes, _SPEED_DOMINANT_RANGE, _SPEED_RECESSIVE_RANGE,
        )
        self.stamina = _quantitative_value(
            self.stamina_genes, _STAMINA_DOMINANT_RANGE, _STAMINA_RECESSIVE_RANGE,
        )

    # -- Breeding -----------------------------------------------------------

    def breed(self, other: "Horse", offspring_name: str) -> "Horse":
        """Breed this horse with *other* and return a new offspring Horse.

        Each gene locus undergoes independent crossover.
        """
        child_base = crossover(self.base_color_gene, other.base_color_gene)
        child_dilution = crossover(self.dilution_gene, other.dilution_gene)

        child_speed_genes = [
            crossover(sg_a, sg_b)
            for sg_a, sg_b in zip(self.speed_genes, other.speed_genes)
        ]
        child_stamina_genes = [
            crossover(st_a, st_b)
            for st_a, st_b in zip(self.stamina_genes, other.stamina_genes)
        ]

        return Horse(
            name=offspring_name,
            base_color_gene=child_base,
            dilution_gene=child_dilution,
            speed_genes=child_speed_genes,
            stamina_genes=child_stamina_genes,
        )

    # -- Display helpers ----------------------------------------------------

    def summary(self) -> str:
        """Return a human-readable summary of this horse."""
        lines = [
            f"Horse: {self.name}",
            f"  Coat color : {self.coat_color.value} "
            f"(base={self.base_color_gene.genotype_str()}, "
            f"dilution={self.dilution_gene.genotype_str()})",
            f"  Speed      : {self.speed} "
            f"(genes: {[g.genotype_str() for g in self.speed_genes]})",
            f"  Stamina    : {self.stamina} "
            f"(genes: {[g.genotype_str() for g in self.stamina_genes]})",
        ]
        return "\n".join(lines)

    def __repr__(self) -> str:
        return (
            f"Horse(name={self.name!r}, coat={self.coat_color.value}, "
            f"speed={self.speed}, stamina={self.stamina})"
        )


# ---------------------------------------------------------------------------
# Quick demo (only when running the module directly)
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    random.seed(42)

    sire = Horse(name="Thunder")
    dam = Horse(name="Blossom")

    print("=== Parents ===")
    print(sire.summary())
    print()
    print(dam.summary())
    print()

    foal = sire.breed(dam, offspring_name="Spark")
    print("=== Offspring ===")
    print(foal.summary())
