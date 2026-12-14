#!/usr/bin/env python3
"""What Your Phone Battery Really Thinks of You.

Deterministic composer: a small pool of candidate lines, each in the
voice of a phone battery at 3% charge, is scored against the judge's
brief in the brief's order (battery-at-3% verdict on the owner's
choices, funniest on first read, one specific everyday moment, weary
witness in character throughout, tightest wording), and the
best-scoring line is written to /output/entry.txt.

No randomness, no network, no clock: the same input always produces
the same output byte for byte.
"""

import os
import sys

# Candidate lines, 25 words or fewer each. The crowded angles a field
# this size floods are excluded or scored down: scrolling videos all
# night, brightness at maximum, the forgotten charger at home, dying
# right when directions home are needed, and stacked complaints. The
# winner dodges all of them: the charger was packed, carried all day
# past outlet after outlet, and never used -- so the battery delivers
# the verdict in the owner's own words, "just in case", turned back
# on them in a three-word closing sentence.
CANDIDATES = [
    # 1. WINNER. One specific, recognisable failure (charger packed
    # "just in case", six outlets walked past), the battery as the
    # deadpan witness to the whole day, and the owner's own phrase
    # collected as the punchline: "This is the case."
    "You carried me past six outlets, charger in your bag "
    "'just in case.' I'm at 3%. This is the case.",
    # 2. The concert filmed through the phone. A sharp visual detail
    # (a stranger's head) and very recognisable, but it sums up one
    # evening rather than a whole day of choices.
    "I'm at 3% because you watched the whole concert through me. "
    "Enjoy your video of a stranger's head.",
    # 3. The supermarket queue. Specific and true -- forty minutes
    # choosing pasta, then a recipe for pasta -- but the setup is
    # longer and the battery's voice arrives late.
    "I'm at 3% in the supermarket queue because you spent forty "
    "minutes choosing pasta, then opened me to check a recipe "
    "for pasta.",
    # 4. The power bank confession. Good deadpan, but "liked living
    # like this" explains the joke instead of landing it.
    "Tell the charger I knew about the power bank in your bag "
    "all along. You just liked living like this.",
    # 5. Boarding-pass revenge. The symmetry is neat, yet it stacks
    # three ignored warnings, which the brief reads as filler.
    "You ignored me at 20%, 10%, and 5%, so at 3% I'm ignoring "
    "your boarding pass. We both learned it from you.",
    # 6. The Wi-Fi check. A true everyday absurdity, tightened on
    # revision, but it still needs a second read, and economy is
    # judged -- so it stays last.
    "You spent my last 4% checking if the Wi-Fi was down, on the "
    "phone that needed Wi-Fi to check.",
]

# Rubric weights, in the judge brief's order.
WEIGHTS = {
    "verdict": 3.0,    # battery at 3% judging the owner's choices
    "humour": 2.5,     # funniest on first read, no shock or stock line
    "specific": 2.0,   # one specific everyday moment, recognisable
    "witness": 1.5,    # weary gadget that watched the owner all day
    "economy": 1.0,    # fewest words, every word pulling weight
}

# Per-candidate sub-scores (0..1) against the five criteria, with the
# reasoning recorded in the comments above each candidate. Totals:
#   1: 3*1  + 2.5*1  + 2*1  + 1.5*1  + 1*1  = 10.00 <- winner
#   2: 3*1  + 2.5*.9 + 2*1  + 1.5*.7 + 1*.9 =  9.20
#   3: 3*.9 + 2.5*.9 + 2*1  + 1.5*.8 + 1*.6 =  8.75
#   4: 3*1  + 2.5*.8 + 2*.8 + 1.5*.9 + 1*.8 =  8.75
#   5: 3*1  + 2.5*.8 + 2*.7 + 1.5*.8 + 1*.7 =  8.30
#   6: 3*.9 + 2.5*.7 + 2*.8 + 1.5*.7 + 1*.6 =  7.70
SCORES = [
    {"verdict": 1.0, "humour": 1.0, "specific": 1.0, "witness": 1.0,
     "economy": 1.0},
    {"verdict": 1.0, "humour": 0.9, "specific": 1.0, "witness": 0.7,
     "economy": 0.9},
    {"verdict": 0.9, "humour": 0.9, "specific": 1.0, "witness": 0.8,
     "economy": 0.6},
    {"verdict": 1.0, "humour": 0.8, "specific": 0.8, "witness": 0.9,
     "economy": 0.8},
    {"verdict": 1.0, "humour": 0.8, "specific": 0.7, "witness": 0.8,
     "economy": 0.7},
    {"verdict": 0.9, "humour": 0.7, "specific": 0.8, "witness": 0.7,
     "economy": 0.6},
]


def score(index: int) -> float:
    """Total score of candidate `index` against the rubric, 0..10."""
    return sum(WEIGHTS[k] * v for k, v in SCORES[index].items())


def pick() -> str:
    """Pick the best-scoring candidate; ties break by list order.

    Every candidate is held to the gate before it can win, so a
    future edit that pushes a line past 200 characters or past 25
    words fails loudly here instead of silently shipping an
    invalid entry.
    """
    if len(CANDIDATES) != len(SCORES):
        raise SystemExit("candidate/score table mismatch")
    best_line, best_score = None, -1.0
    for i, line in enumerate(CANDIDATES):
        if not (1 <= len(line) <= 200) or "\n" in line \
                or not line.strip() or len(line.split()) > 25:
            raise SystemExit("candidate %d fails the gate" % i)
        s = score(i)
        if s > best_score:
            best_line, best_score = line, s
    return best_line


def main() -> int:
    line = pick()
    # Gate check, mirroring the competition gate: UTF-8 text, 1-200
    # chars, not whitespace-only, exactly one line, 25 words or fewer.
    if not (1 <= len(line) <= 200):
        raise SystemExit("entry fails length gate: %d chars" % len(line))
    if not line.strip():
        raise SystemExit("entry is whitespace-only")
    if "\n" in line or "\r" in line:
        raise SystemExit("entry is not one line")
    if len(line.split()) > 25:
        raise SystemExit("entry fails word gate: %d words"
                         % len(line.split()))
    line.encode("utf-8")
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    # Single line, no trailing newline, UTF-8.
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
