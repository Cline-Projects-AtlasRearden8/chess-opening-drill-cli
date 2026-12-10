# STATUS: Chance Opening Drill

## What was built

**Chance Opening Drill** - a Python CLI tool for adult chess players returning to the game who drill openings on paper.

### Core functionality

- **Randomized opening-line prompts**: Selects a random opening from a PGN repertoire and displays the first N moves as a prompt
- **Response scoring**: Evaluates user input against the full opening sequence, reporting correct moves and percentage
- **Mistake tracking**: Logs each mistake with timestamp, expected move, and user's incorrect move
- **Progress export**: Session summary exported as JSON; mistake records exported as CSV for spreadsheet analysis

### Technical details

- **Offline-first**: No internet dependency, no API keys, no accounts required
- **Standard library only**: Uses only Python built-in modules (`argparse`, `csv`, `json`, `random`, `sys`, `pathlib`, `datetime`)
- **PGN input**: Reads opening sequences from PGN files or plain-text files with one move sequence per line
- **CLI interface**: `opening_drill.py [pgn_file] [--max-moves N] [--export-json PATH] [--export-csv PATH]`

### Files created

| File | Description |
|---|---|
| `idea.md` | Quality gate Step 0: problem statement, target user, alternatives, verdict |
| `opening_drill.py` | Main CLI tool (≈200 lines of Python) |
| `LICENSE` | MIT License copyright 2026 Asdale Dynamics, LLC |
| `README.md` | Usage guide, feature list, Asdale Dynamics, LLC credit |
| `tests/test_opening_drill.py` | 13 pytest tests covering all major functions |
| `test_openings.pgn` | Sample PGN file with 4 opening sequences for demos |
| `STATUS.md` | This file |
| `.git/` | Git repository for version tracking |

## How to run

```bash
# With a PGN file of opening sequences
python3 opening_drill.py openings.pgn

# With built-in example openings (no file needed)
python3 opening_drill.py

# Show only first 3 moves of each prompt
python3 opening_drill.py openings.pgn --max-moves 3

# Export session summary as JSON
python3 opening_drill.py openings.pgn --export-json progress.json

# Export mistake records as CSV
python3 opening_drill.py openings.pgn --export-csv mistakes.csv
```

## Verification results

- **13/13 pytest tests pass** - all unit tests pass offline
- **CLI help works**: `python3 opening_drill.py --help` displays correct usage
- **PGN parsing**: Correctly handles PGN header format `{1. e4 e5 Nf3 Nc6}` and plain text
- **Scoring logic**: Perfect responses score 100%, partial responses report correct move count and percentage
- **Export formats**: JSON and CSV exports produce valid, parseable output
- **End-to-end drilling**: Interactive session correctly prompts, scores, tracks mistakes, and exports
- **Datetime consistency**: Fixed `datetime.now().replace(tzinfo=None).isoformat() + "Z"` → `datetime.now().isoformat()` for consistent timestamps

## Known gaps

- No GUI - terminal-only interface (intentional, keeps tool lightweight and offline)
- No automatic opening book generation - user must provide a PGN file or rely on built-in examples
- Mistake log (`mistakes.log`) is written to current working directory - not configurable via CLI flag in this version
- Single-session focus - tracking across multiple sessions would require additional data management
- No batch mode - each session drills one opening at a time
- No persistence of session state between runs (each run starts fresh)
