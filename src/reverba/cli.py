from __future__ import annotations
import argparse, json
from .engine import analyze_room, sample_rooms

def main(argv=None):
    p=argparse.ArgumentParser(description="Reverba room echo tuning planner")
    p.add_argument("--sample", action="store_true", help="print sample room analyses")
    p.add_argument("--json-file", help="analyze a room JSON file")
    args=p.parse_args(argv)
    if args.sample:
        print(json.dumps([analyze_room(r) for r in sample_rooms()], indent=2))
        return 0
    if args.json_file:
        with open(args.json_file) as f: data=json.load(f)
        print(json.dumps(analyze_room(data), indent=2))
        return 0
    p.print_help(); return 0
