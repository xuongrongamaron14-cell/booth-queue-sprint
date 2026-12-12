"""Compile and validate the gameplay scenarios used in the browser."""

import argparse
import json
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MARKER = "/* FIXTURE_START */\n/* FIXTURE_END */"


@dataclass(frozen=True)
class ScenarioResult:
    """Expected reference outcome for a fault-free run."""

    hold_ids: tuple[int, ...]
    callback_ids: tuple[int, ...]
    final_queue: tuple[int, ...]
    score: int


def validate_capacity(state):
    """Use -1 for unknown and 0 for independently confirmed full."""
    if not isinstance(state, list) or len(state) != 3:
        raise ValueError("Each snapshot must describe three stations")
    if any(type(slot) is not int or slot not in (-1, 0, 1, 2, 3) for slot in state):
        raise ValueError("Station capacity must be unknown (-1) or an integer from 0 to 3")


def verify(data):
    """Check structure, coverage, deterministic callback order and max score."""
    rounds, capacities = data["rounds"], data["callback_capacity"]
    if len(rounds) != 3 or len(capacities) != 3:
        raise ValueError("Expected three rounds and three callback snapshots")
    held, callbacks, queue, seen = [], [], [], set()
    visitor_id = 0
    for events, fresh in zip(rounds, capacities):
        if len(events) != 4:
            raise ValueError("Expected four visitors per round")
        validate_capacity(fresh)
        for request, snapshot in events:
            if type(request) is not int or not 0 <= request < 3:
                raise ValueError("Unknown requested station")
            validate_capacity(snapshot)
            visitor_id += 1
            available = snapshot[request]
            seen.add((available > 0) - (available < 0))
            if available <= 0:
                held.append(visitor_id)
                queue.append((visitor_id, request))
        # Wait age is preserved, but an unavailable station does not block
        # a younger visitor with a different, now-confirmed station.
        eligible = next((v for v in queue if fresh[v[1]] > 0), None)
        if eligible is not None:
            queue.remove(eligible)
        callbacks.append(eligible[0] if eligible is not None else 0)
    if seen != {-1, 0, 1}:
        raise ValueError("Scenarios must exercise unknown, full and available requests")
    return ScenarioResult(tuple(held), tuple(callbacks),
                          tuple(v[0] for v in queue), (visitor_id + len(callbacks)) * 100)


def build(data, output):
    """Generate a single self-contained artifact from validated scenarios."""
    result = verify(data)
    template = (ROOT / "game.template.html").read_text(encoding="utf-8")
    if template.count(MARKER) != 1:
        raise ValueError("Expected one application fixture marker")
    fixture = "\n".join((
        "const rounds = " + json.dumps(data["rounds"], separators=(",", ":")) + ";",
        "const recallStates = " + json.dumps(data["callback_capacity"], separators=(",", ":")) + ";",
    ))
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(template.replace(MARKER, fixture), encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist" / "index.html")
    options = parser.parse_args()
    data = json.loads((ROOT / "scenarios.json").read_text(encoding="utf-8"))
    print(build(data, options.output))


if __name__ == "__main__":
    main()
