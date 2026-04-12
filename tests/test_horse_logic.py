"""Tests for core.horse_logic module."""

import random

import pytest

from core.horse_logic import (
    Allele,
    CoatColor,
    Gene,
    Horse,
    crossover,
    resolve_coat_color,
)


# ---------------------------------------------------------------------------
# Gene basics
# ---------------------------------------------------------------------------

class TestGene:
    def test_homozygous_dominant(self):
        g = Gene.homozygous_dominant()
        assert g.allele_a is Allele.DOMINANT
        assert g.allele_b is Allele.DOMINANT
        assert g.is_dominant_expressed()
        assert g.genotype_str() == "DD"

    def test_homozygous_recessive(self):
        g = Gene.homozygous_recessive()
        assert g.allele_a is Allele.RECESSIVE
        assert g.allele_b is Allele.RECESSIVE
        assert not g.is_dominant_expressed()
        assert g.genotype_str() == "dd"

    def test_heterozygous(self):
        g = Gene.heterozygous()
        assert g.is_dominant_expressed()
        assert g.genotype_str() == "Dd"

    def test_pick_random_allele_returns_one_of_two(self):
        g = Gene.heterozygous()
        for _ in range(50):
            allele = g.pick_random_allele()
            assert allele in (Allele.DOMINANT, Allele.RECESSIVE)

    def test_random_gene_has_valid_alleles(self):
        for _ in range(20):
            g = Gene.random()
            assert g.allele_a in (Allele.DOMINANT, Allele.RECESSIVE)
            assert g.allele_b in (Allele.DOMINANT, Allele.RECESSIVE)


# ---------------------------------------------------------------------------
# Crossover
# ---------------------------------------------------------------------------

class TestCrossover:
    def test_crossover_returns_gene(self):
        parent_a = Gene.homozygous_dominant()
        parent_b = Gene.homozygous_recessive()
        child = crossover(parent_a, parent_b)
        assert isinstance(child, Gene)

    def test_crossover_dd_x_dd_always_dd(self):
        """Two homozygous recessive parents can only produce dd offspring."""
        pa = Gene.homozygous_recessive()
        pb = Gene.homozygous_recessive()
        for _ in range(50):
            child = crossover(pa, pb)
            assert child.genotype_str() == "dd"

    def test_crossover_DD_x_DD_always_DD(self):
        """Two homozygous dominant parents can only produce DD offspring."""
        pa = Gene.homozygous_dominant()
        pb = Gene.homozygous_dominant()
        for _ in range(50):
            child = crossover(pa, pb)
            assert child.genotype_str() == "DD"

    def test_crossover_Dd_x_Dd_produces_valid_genotypes(self):
        """Heterozygous x heterozygous should produce DD, Dd, or dd."""
        pa = Gene.heterozygous()
        pb = Gene.heterozygous()
        seen = set()
        for _ in range(200):
            child = crossover(pa, pb)
            seen.add(child.genotype_str())
        # With 200 trials we should see all three genotypes
        assert seen == {"DD", "Dd", "dd"}


# ---------------------------------------------------------------------------
# Coat color resolution
# ---------------------------------------------------------------------------

class TestCoatColor:
    def test_black(self):
        assert resolve_coat_color(
            Gene.homozygous_dominant(), Gene.homozygous_dominant()
        ) == CoatColor.BLACK

    def test_buckskin(self):
        assert resolve_coat_color(
            Gene.homozygous_dominant(), Gene.homozygous_recessive()
        ) == CoatColor.BUCKSKIN

    def test_chestnut(self):
        assert resolve_coat_color(
            Gene.homozygous_recessive(), Gene.homozygous_dominant()
        ) == CoatColor.CHESTNUT

    def test_palomino(self):
        assert resolve_coat_color(
            Gene.homozygous_recessive(), Gene.homozygous_recessive()
        ) == CoatColor.PALOMINO


# ---------------------------------------------------------------------------
# Horse
# ---------------------------------------------------------------------------

class TestHorse:
    def test_horse_creation(self):
        h = Horse(name="TestHorse")
        assert h.name == "TestHorse"
        assert isinstance(h.coat_color, CoatColor)
        assert isinstance(h.speed, float)
        assert isinstance(h.stamina, float)
        assert h.speed > 0
        assert h.stamina > 0

    def test_breed_returns_horse(self):
        random.seed(1)
        sire = Horse(name="Sire")
        dam = Horse(name="Dam")
        foal = sire.breed(dam, "Foal")
        assert isinstance(foal, Horse)
        assert foal.name == "Foal"

    def test_breed_gene_count_preserved(self):
        random.seed(2)
        sire = Horse(name="A")
        dam = Horse(name="B")
        foal = sire.breed(dam, "C")
        assert len(foal.speed_genes) == len(sire.speed_genes)
        assert len(foal.stamina_genes) == len(sire.stamina_genes)

    def test_summary_contains_key_info(self):
        random.seed(3)
        h = Horse(name="Star")
        s = h.summary()
        assert "Star" in s
        assert "Coat color" in s
        assert "Speed" in s
        assert "Stamina" in s

    def test_deterministic_with_seed(self):
        """Same seed should produce identical horses."""
        random.seed(99)
        h1 = Horse(name="X")
        random.seed(99)
        h2 = Horse(name="X")
        assert h1.speed == h2.speed
        assert h1.stamina == h2.stamina
        assert h1.coat_color == h2.coat_color
