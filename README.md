# Reverba

Reverba is a local-first Python FastAPI web app that translates Sabine-style reverberation time, equivalent absorption area, early reflections, flutter echo, and speech-clarity heuristics into practical household room-echo tuning cards. It is built for remote workers, renters, families, tutors, musicians, and anyone trying to understand why a room sounds hollow without uploading audio or buying random gadgets.

## Features

- Estimate qualitative RT60 from room volume and coarse absorption inventory.
- Separate echo/reverberant blur from background-noise masking and device/hearing-accessibility issues.
- Identify likely reflection paths: floor bounce, table, glass/window, and parallel-wall flutter.
- Rank renter-safe treatments: move mic/seating, rugs, curtains, bookshelves/fabric art, distributed softening.
- Web UI, JSON API, and CLI sample analyzer.

## Install

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"
```

## Run

```bash
uvicorn reverba.main:app --host 127.0.0.1 --port 9879
```

Open <http://127.0.0.1:9879>.

## CLI

```bash
reverba --sample
python -m reverba --json-file room.json
```

Example JSON:

```json
{
  "name": "Glassy call nook",
  "length_m": 4,
  "width_m": 3,
  "height_m": 2.6,
  "activities": ["calls"],
  "surfaces": [{"material": "glass", "area_m2": 5}, {"material": "tile", "area_m2": 12}],
  "symptoms": [{"symptom_type": "hollow_call", "severity": 4}],
  "hard_parallel_walls": true
}
```

## Test

```bash
pytest tests/ -q
```

## Safety boundaries

Reverba is not a professional studio acoustics calculator, hearing test, decibel exposure tool, affiliate shop, or neighbor-noise complaint system. Recommendations are conservative and reversible, with warnings for background noise, device settings, rental damage, blocked vents, fire-risk fabrics, and accessibility escalation.
