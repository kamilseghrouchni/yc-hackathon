"""Smoke tests that run without access to the atlas."""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))


def test_perturbation_search_tokens():
    from ych.schema import GeneExpressionRecord

    record = GeneExpressionRecord(
        dataset_uid="ds1",
        assay="sci-Plex",
        cell_line="A549",
        additional_metadata=None,
        is_control=False,
        chemical_perturbation_uid=["1cc9893f-4998-4445-9da4-2d65823b2477"],
        chemical_perturbation_concentration=[10.0],
        chemical_perturbation_additional_metadata=None,
        genetic_perturbation_gene_index=[42],
        genetic_perturbation_method=["CRISPRi"],
        genetic_perturbation_concentration=None,
        genetic_perturbation_additional_metadata=None,
        gene_indices=b"",
        counts=b"",
    )
    tokens = record.perturbation_search_string.split()
    assert "SM:1cc9893f499844459da42d65823b2477" in tokens
    assert "GENE_ID:42" in tokens
    assert "METHOD:CRISPRi" in tokens


def test_search_text_refuses_large_tables():
    from db_connect import search_text

    with pytest.raises(ValueError):
        search_text(None, "gene_expression", "assay", "x")


def test_db_uri_comes_from_environment(monkeypatch):
    import importlib

    monkeypatch.setenv("LANCEDB_URI", "/tmp/some_lancedb")
    import db_connect

    importlib.reload(db_connect)
    assert db_connect.DB_URI == "/tmp/some_lancedb"
