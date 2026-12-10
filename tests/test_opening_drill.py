"""Pytest tests for the Chance Opening Drill CLI tool."""

import json
import csv
import tempfile
import os
from pathlib import Path

from opening_drill import (
    parse_moves,
    load_openings,
    select_random_opening,
    format_prompt,
    score_response,
    track_mistake,
    export_progress_json,
    export_progress_csv,
)


def test_parse_moves_pgn_format():
    """Test PGN header format parsing."""
    pgn = """{1. e4 e5 Nf3 Nc6}
{1. d4 d5 c4 e6}"""
    sequences = parse_moves(pgn)
    assert len(sequences) == 2
    assert sequences[0] == ["e4", "e5", "Nf3", "Nc6"]
    assert sequences[1] == ["d4", "d5", "c4", "e6"]


def test_parse_moves_plain_text():
    """Test plain text move format parsing."""
    pgn = "e4 e5 Nf3 Nc6\nd4 d5 c4 e6"
    sequences = parse_moves(pgn)
    assert len(sequences) == 2
    assert sequences[0] == ["e4", "e5", "Nf3", "Nc6"]
    assert sequences[1] == ["d4", "d5", "c4", "e6"]


def test_parse_moves_empty():
    """Test that empty input returns empty list."""
    sequences = parse_moves("")
    assert sequences == []


def test_load_openings():
    """Test loading openings from a PGN file."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".pgn", delete=False) as f:
        f.write("{1. e4 e5 Nf3 Nc6}\n{1. d4 d5 c4 e6}\n")
        path = Path(f.name)
    try:
        sequences = load_openings(path)
        assert len(sequences) == 2
        assert sequences[0] == ["e4", "e5", "Nf3", "Nc6"]
    finally:
        path.unlink()


def test_select_random_opening():
    """Test that a random opening is selected from the sequences."""
    sequences = [["e4", "e5"], ["d4", "d5"], ["c4", "c5"]]
    opening = select_random_opening(sequences)
    assert opening in sequences


def test_format_prompt():
    """Test prompt formatting."""
    sequence = ["e4", "e5", "Nf3"]
    prompt = format_prompt(sequence)
    assert prompt == "e4 e5 Nf3"
    prompt_limited = format_prompt(sequence, max_moves=2)
    assert prompt_limited == "e4 e5"


def test_score_perfect():
    """Test scoring a perfect response."""
    sequence = ["e4", "e5", "Nf3"]
    result = score_response(sequence, "e4 e5 Nf3")
    assert result["correct_moves"] == 3
    assert result["percentage"] == 100.0
    assert result["mistake"] is None


def test_score_partial():
    """Test scoring a partial response."""
    sequence = ["e4", "e5", "Nf3", "Nc6"]
    result = score_response(sequence, "e4 e5")
    assert result["correct_moves"] == 2
    assert result["percentage"] == 50.0
    assert result["mistake"] is not None
    assert result["mistake"]["expected_next"] == "Nf3"


def test_score_full_sequence():
    """Test that full sequence is included in result."""
    sequence = ["e4", "e5", "Bc4"]
    result = score_response(sequence, "e4")
    assert result["full_sequence"] == "e4 e5 Bc4"


def test_track_mistake():
    """Test that mistake tracking creates a valid JSON record."""
    with tempfile.TemporaryDirectory() as tmpdir:
        log_path = Path(tmpdir) / "mistakes.log"
        mistake_data = {
            "expected_next": "Nf3",
            "user_provided": "Bc4",
            "full_sequence": "e4 e5 Nf3",
        }
        track_mistake(mistake_data, log_path)
        assert log_path.exists()
        record = json.loads(log_path.read_text(encoding="utf-8"))
        assert record["mistake"] == "Nf3"
        assert record["user_provided"] == "Bc4"


def test_export_progress_json():
    """Test JSON export of progress data."""
    with tempfile.TemporaryDirectory() as tmpdir:
        json_path = Path(tmpdir) / "progress.json"
        progress = {
            "opening_shown": "e4 e5 Nf3",
            "attempts": 1,
            "mistakes_logged": 0,
            "percentage": 100.0,
        }
        export_progress_json(progress, json_path)
        assert json_path.exists()
        data = json.loads(json_path.read_text(encoding="utf-8"))
        assert data == progress


def test_export_progress_csv():
    """Test CSV export of mistake records."""
    with tempfile.TemporaryDirectory() as tmpdir:
        csv_path = Path(tmpdir) / "mistakes.csv"
        records = [
            {
                "timestamp": "2026-01-15T12:00:00Z",
                "expected": "Nf3",
                "user": "Bc4",
                "sequence": "e4 e5 Nf3",
                "attempt": 1,
            }
        ]
        export_progress_csv(records, csv_path)
        assert csv_path.exists()
        with open(csv_path, encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        assert len(rows) == 1
        assert rows[0]["expected"] == "Nf3"
        assert rows[0]["user"] == "Bc4"


def test_score_with_ooo():
    """Test scoring castling moves."""
    sequence = ["O-O", "e5"]
    result = score_response(sequence, "O-O e5")
    assert result["correct_moves"] == 2
    assert result["percentage"] == 100.0
