# Chance Opening Drill

A Python CLI tool for adult chess players returning to the game who drill openings on paper. Generates randomized opening-line prompts, scores responses, tracks mistakes, and exports progress to JSON/CSV. Offline-first, no API keys, no game assets.

## Usage

```bash
# Run with a PGN file containing opening sequences
python3 opening_drill.py openings.pgn

# Run with built-in example openings (no file needed)
python3 opening_drill.py

# Limit the number of moves shown in the prompt
python3 opening_drill.py openings.pgn --max-moves 3

# Export session summary as JSON
python3 opening_drill.py openings.pgn --export-json progress.json

# Export mistake records as CSV
python3 opening_drill.py openings.pgn --export-csv mistakes.csv
```

## Features

- **Randomized prompts**: Selects a random opening from your repertoire and shows the first N moves
- **Scoring**: Immediate feedback on how many moves were correct
- **Mistake tracking**: Logs mistakes with timestamps and expected vs. actual moves
- **Progress export**: JSON and CSV formats for analysis in spreadsheets
- **Offline-first**: No internet required, no API keys, no accounts
- **Standard library only**: No external dependencies beyond Python's built-in modules

## Data Format

Openings are stored in PGN files or plain-text files with one move sequence per line, space-separated moves:

```
e4 e5 Nf3 Nc6
d4 d5 c4 e6
e4 c5
e4 e5 Bc4
```

## For Asdale Dynamics, LLC

This tool is part of Asdale Dynamics, LLC's portfolio of beginner-friendly,
local-first AI education and practical tools. See [dylanasdale.github.io](https://dylanascale.github.io)
for more information.

---

**Copyright 2026 Asdale Dynamics, LLC**
LICENSE: MIT
README: Credits Asdale Dynamics, LLC
