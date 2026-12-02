"""Find floating retained islands and preview proposed stencil bridges."""
import argparse
from collections import deque
import json
from pathlib import Path

SIDES = [(-1, 0), (0, -1), (0, 1), (1, 0)]
DIAGONALS = [(-1, -1), (-1, 1), (1, -1), (1, 1)]


def analyze(text, adjacency=4, include_bridges=False):
    rows = text.strip("\n").splitlines()
    if not rows or not 1 <= len(rows[0]) <= 200 or len(rows) > 200:
        raise ValueError("Use a rectangular grid from 1 x 1 to 200 x 200")
    height, width = len(rows), len(rows[0])
    if any(len(row) != width or set(row) - {"#", ".", "+"} for row in rows):
        raise ValueError("Each row needs the same width and only #, ., or + cells")
    if adjacency not in (4, 8):
        raise ValueError("Choose adjacency 4 or 8")
    neighbors = SIDES if adjacency == 4 else SIDES + DIAGONALS
    retained = {"#", "+"} if include_bridges else {"#"}
    bridges = sum(row.count("+") for row in rows)
    seen = set()
    supported_cells = supported_components = 0
    islands = []
    for row in range(height):
        for column in range(width):
            origin = row, column
            if origin in seen or rows[row][column] not in retained:
                continue
            queue = deque([origin])
            seen.add(origin)
            count = contacts = 0
            while queue:
                r, c = queue.popleft()
                count += 1
                if r in (0, height - 1) or c in (0, width - 1):
                    contacts += 1
                for dr, dc in neighbors:
                    adjacent = r + dr, c + dc
                    ar, ac = adjacent
                    if 0 <= ar < height and 0 <= ac < width and adjacent not in seen and rows[ar][ac] in retained:
                        seen.add(adjacent)
                        queue.append(adjacent)
            if contacts:
                supported_components += 1
                supported_cells += count
            else:
                islands.append({"first_row": row + 1, "first_column": column + 1, "cells": count})
    return {"rows": height, "columns": width, "adjacency": adjacency, "proposed_bridge_cells": bridges,
            "include_bridges": include_bridges, "supported_components": supported_components,
            "supported_cells": supported_cells, "islands": islands}


def render(report):
    rows = [f"{report['columns']} x {report['rows']} grid | {report['adjacency']}-neighbor connectivity",
            f"{report['supported_components']} frame-connected components | {report['supported_cells']} supported cells",
            f"{report['proposed_bridge_cells']} proposed bridge cells | "
            f"{'included' if report['include_bridges'] else 'excluded'}",
            f"{len(report['islands'])} islands"]
    for island in report["islands"]:
        rows.append(f"ISLAND  row {island['first_row']} / column {island['first_column']} | {island['cells']} cells")
    return "\n".join(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--adjacency", type=int, choices=(4, 8), default=4)
    parser.add_argument("--include-bridges", action="store_true", help="treat proposed + cells as retained")
    parser.add_argument("--json", action="store_true", help="write the full report as JSON")
    args = parser.parse_args()
    try:
        report = analyze(args.file.read_text(encoding="utf-8"), args.adjacency, args.include_bridges)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2) if args.json else render(report))


if __name__ == "__main__":
    main()
