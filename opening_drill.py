#!/usr/bin/env python3
"""Chance Opening Drill - CLI tool for drilling chess openings.

Generates randomized opening-line prompts, scores responses,
tracks mistakes, and exports progress to JSON/CSV. Offline-first,
no API keys, no game assets. Designed for adult chess players
returning to the game who drill openings on paper.
"""

import argparse
import csv
import json
import random
import sys
from pathlib import Path
from datetime import datetime


THEME = "Chance Opening Drill"


def parse_moves(pgn_text: str) -> list[list[str]]:
    """Extract opening move sequences from PGN text.

    Returns a list of move lists, one per game/opening in the PGN.
    Only the first phase (opening moves before any tactic/complexity)
    is captured per game. Handles PGN header format {1. e4 e5 ...}.
    """
    sequences: list[list[str]] = []
    for line in pgn_text.splitlines():
        line = line.strip()
        if not line or line.startswith("%"):
            continue
        # Skip PGN header braces: {1. e4 e5 ...}
        if line.startswith("{") and line.endswith("}"):
            line = line[1:-1].strip()
        tokens = line.split()
        moves = []
        for token in tokens:
            # Strip PGN move markers
            t = token.strip(".!{}")
            t = t.strip("...")
            if not t:
                continue
            # Stop at result markers
            if t in ("1-0", "0-1", "1/2-1/2", "*"):
                break
            # Filter out numeric result tokens like 1 2 0
            if t in ("1", "2", "0"):
                continue
            # Accept standard algebraic notation tokens
            if t and (t[0].isalpha() or (t[0].isdigit() and len(t) > 1) or t in ("O-O", "O-O-O", "x", "+", "#")):
                moves.append(t)
        if moves:
            sequences.append(moves)
    return sequences


def load_openings(path: Path) -> list[list[str]]:
    """Load opening move sequences from a PGN file or plain move file."""
    if not path.exists():
        print(f"[error] File not found: {path}", file=sys.stderr)
        sys.exit(1)
    text = path.read_text(encoding="utf-8")
    return parse_moves(text)


def select_random_opening(sequences: list[list[str]]) -> list[str]:
    """Pick a random opening sequence from the available ones."""
    if not sequences:
        print("[error] No opening sequences found. Add a PGN file with opening moves.", file=sys.stderr)
        sys.exit(1)
    return random.choice(sequences)


def format_prompt(sequence: list[str], max_moves: int | None = None) -> str:
    """Format the opening moves as a prompt string."""
    moves_to_show = sequence[:max_moves] if max_moves else sequence
    return " ".join(moves_to_show)


def get_user_input(prompt_str: str) -> str:
    """Get user input with the given prompt."""
    return input(f"{prompt_str} ")


def score_response(sequence: list[str], user_moves: str) -> dict:
    """Score the user's response against the full opening sequence.

    Returns a dict with correctness, moved count, and mistake info.
    """
    user_list = [m for m in user_moves.split() if m]
    expected = sequence

    correct = 0
    for i, m in enumerate(user_list):
        if i < len(expected) and m == expected[i]:
            correct += 1
        else:
            break

    mistake_info = None
    if correct < len(expected):
        mistake_move = user_list[correct] if correct < len(user_list) else None
        mistake_info = {
            "expected_next": expected[correct] if correct < len(expected) else None,
            "user_provided": mistake_move,
        }

    return {
        "correct_moves": correct,
        "total_in_sequence": len(expected),
        "percentage": round(correct / len(expected) * 100, 1) if expected else 0.0,
        "mistake": mistake_info,
        "full_sequence": " ".join(expected),
    }


def track_mistake(mistake_data: dict, log_path: Path) -> None:
    """Append a mistake record to the mistake log file."""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "timestamp": datetime.now().replace(tzinfo=None).isoformat() + "Z",
        "mistake": mistake_data.get("expected_next"),
        "user_provided": mistake_data.get("user_provided"),
        "sequence": mistake_data.get("full_sequence"),
    }
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


def export_progress_json(progress: dict, path: Path) -> None:
    """Export progress data to a JSON file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(progress, f, indent=2, sort_keys=True)


def export_progress_csv(records: list[dict], path: Path) -> None:
    """Export mistake/attempt records to a CSV file."""
    if not records:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    keys = records[0].keys()
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(records)


def run_drill(
    sequences: list[list[str]],
    max_moves: int | None = None,
    export_json: Path | None = None,
    export_csv: Path | None = None,
) -> dict:
    """Run a single drill session.

    Returns summary dict with session statistics.
    """
    opening = select_random_opening(sequences)
    shown = format_prompt(opening, max_moves)
    print(f"\n{THEME}")
    print("=" * len(THEME))
    print(f"Opening prompt: {shown}")
    print("(Enter moves separated by spaces. Type 'quit' to exit.)")

    attempts = 0
    mistakes_logged = 0
    csv_records: list[dict] = []

    while True:
        user_input = get_user_input("Your move:")
        if user_input.strip().lower() in ("quit", "exit", "q"):
            break

        attempts += 1
        result = score_response(opening, user_input)

        if result["correct_moves"] == len(opening):
            print(f"Correct! You nailed the opening. ({result['percentage']}%)")
            break

        print(
            f"Partial: {result['correct_moves']}/{len(opening)} moves correct "
            f"({result['percentage']}%)."
        )
        if result["mistake"]:
            exp = result["mistake"]["expected_next"]
            provided = result["mistake"]["user_provided"]
            print(f"Mistake at move {result['correct_moves'] + 1}: expected {exp}, you played {provided}")
            track_mistake(result["mistake"], Path("mistakes.log"))
            mistakes_logged += 1
            csv_records.append(
                {
                    "timestamp": datetime.now().replace(tzinfo=None).isoformat() + "Z",
                    "expected": exp,
                    "user": provided,
                    "sequence": result["full_sequence"],
                    "attempt": attempts,
                }
            )

        continue_choice = get_user_input(
            "Try the same opening again, or type 'new' for a new opening?"
        )
        if continue_choice.strip().lower() in ("new", "next"):
            break

    summary = {
        "opening_shown": " ".join(opening),
        "attempts": attempts,
        "mistakes_logged": mistakes_logged,
        "percentage": round((len(opening) - mistakes_logged) / len(opening) * 100, 2)
        if len(opening) > 0
        else 0.0,
    }

    if export_json:
        export_progress_json(summary, export_json)
    if export_csv and csv_records:
        export_progress_csv(csv_records, export_csv)

    return summary


def main(argv: list[str] | None = None) -> None:
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        prog="opening_drill",
        description="Drill chess openings with randomized prompts. "
        "Offline-first, no API keys required.",
    )
    parser.add_argument(
        "pgn_file",
        nargs="?",
        default=None,
        help="PGN file or plain-text file with opening move sequences "
        "(one sequence per line, space-separated moves)",
    )
    parser.add_argument(
        "--max-moves",
        type=int,
        default=None,
        help="Maximum number of moves to show in the prompt (rest of sequence hidden)",
    )
    parser.add_argument(
        "--export-json",
        type=Path,
        default=None,
        help="Path to export session summary as JSON",
    )
    parser.add_argument(
        "--export-csv",
        type=Path,
        default=None,
        help="Path to export mistake records as CSV",
    )
    args = parser.parse_args(argv)

    if args.pgn_file:
        sequences = load_openings(Path(args.pgn_file))
    else:
        example = [
            ["e4", "e5", "Nf3", "Nc6"],
            ["d4", "d5", "c4", "e6"],
            ["e4", "c5"],
            ["e4", "e5", "Bc4"],
        ]
        sequences = example
        print("[info] No PGN file provided; using built-in example openings.")

    if not sequences:
        print("[error] No opening sequences available.", file=sys.stderr)
        sys.exit(1)

    summary = run_drill(
        sequences,
        max_moves=args.max_moves,
        export_json=args.export_json,
        export_csv=args.export_csv,
    )

    print("\n--- Session Summary ---")
    print(f"Opening: {summary['opening_shown']}")
    print(f"Attempts: {summary['attempts']}")
    print(f"Mistakes: {summary['mistakes_logged']}")
    print(f"Success rate: {summary['percentage']}%")
    print("Thanks for drilling! \U0001f3b2")


if __name__ == "__main__":
    main()
