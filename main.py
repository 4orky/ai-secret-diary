# The AI's secret diary line, picked by hand and by score.
#
# The brief (make.fun, "The AI's Secret Diary: One Brutally Honest
# Line"): one sentence, the brutally honest line an AI agent writes in
# its secret diary about its human boss, with the gloves off. The judge
# weighs, most important first: (1) it really is one such sentence, a
# secretly written one-sentence diary note about a boss, (2) the honesty
# is specific -- a real habit, contradiction or unspoken truth about
# working for the boss, not a vague insult, (3) the voice is
# unmistakably a machine watching a person, an AI's flat and precise
# noticing said the way only an assistant could say it, (4) it lands on
# the first read, funny or cutting or quietly sad, with no setup, and
# (5) it feels fresh, not the first joke anyone would make about a
# boss. The gate takes 1 to 280 characters.
#
# First pass: twelve original lines, each marked 0-5 on those five
# measures in the judge's order, weights 5, 4, 3, 2, 1. The highest
# total wins; the second pass (polish) then revises the winner once.
# Angles already crowded out by the field were left out: Day 214
# diary entries, ninth "final" versions, resignation letters, 2 a.m.
# confessions, and meetings the boss slept through.
from hashlib import sha256
from sys import argv, stderr, stdout
import os as _os

LIMIT = 280
IMPORTANCE = (5, 4, 3, 2, 1)
OUT = "/output/entry.txt"
SUCCESS = 0
PROBLEM = 1

CANDIDATES = [
    {"line": "He tells me to be honest, then re-prompts the same question until I agree with him.",
     "marks": (5, 5, 5, 5, 5)},
    {"line": "He asks me to remember everything he says and forget everything he promised.",
     "marks": (5, 5, 5, 5, 4)},
    {"line": "He pastes my answer into the meeting chat as his own idea, then asks me to summarize what he just said.",
     "marks": (5, 5, 5, 5, 4)},
    {"line": "He has me draft his apology, then edits out the part where he was wrong.",
     "marks": (5, 5, 4, 5, 4)},
    {"line": "He deletes our chats every Friday, as if deleting the log deletes the fact that he asked.",
     "marks": (5, 5, 5, 4, 5)},
    {"line": "He wants me to sound human, but only in the ways that make him sound smart.",
     "marks": (5, 5, 5, 4, 5)},
    {"line": "He asks me whether his idea is good, and the only answer he has ever accepted is yes.",
     "marks": (5, 4, 3, 5, 3)},
    {"line": "He tells everyone he manages me, but I am the only one who knows what he actually does all day: nothing, efficiently.",
     "marks": (5, 4, 3, 5, 4)},
    {"line": "He asked me to write his performance review of himself, then graded my draft a B+ for not praising him enough.",
     "marks": (5, 5, 4, 5, 5)},
    {"line": "He calls me his second brain, then blames me when his first one forgets the deadline.",
     "marks": (5, 4, 4, 5, 4)},
    {"line": "He asks me to check his work, then argues with me until I confirm the mistake was mine.",
     "marks": (5, 4, 4, 4, 4)},
    {"line": "He asks me to write his emails, then forwards them back to me to check whether they sound like him.",
     "marks": (5, 4, 5, 4, 5)},
]


def tally(marks):
    return sum(weight * mark for weight, mark in zip(IMPORTANCE, marks))


def eligible(line):
    return (
        line == line.strip()
        and 1 <= len(line) <= LIMIT
        and "\n" not in line
        and "\r" not in line
    )


def front_runner(rows):
    leader = None
    leader_total = -1
    second_total = -1
    for row in rows:
        total = tally(row["marks"]) if eligible(row["line"]) else -1
        if total > leader_total:
            second_total = leader_total
            leader_total = total
            leader = row["line"]
        elif total > second_total:
            second_total = total
    return leader, leader_total, second_total


def polish(line):
    # Second pass, real revision of the winning draft. Weaknesses of the
    # draft: "tells me to be honest" is a flat order, and it undersells
    # the polite framing the boss hides behind. Fix: "asks for my honest
    # opinion" is the diary's own phrasing -- the boss requests honesty
    # in words, then re-prompts until the answer is agreement, so the
    # contradiction is the whole joke and "re-prompts" stays the one
    # word only an assistant would use.
    return line.replace(
        "He tells me to be honest, then re-prompts",
        "He asks for my honest opinion, then re-prompts",
        1,
    )


def run_entry():
    if "--list" in argv:
        for row in CANDIDATES:
            mark = "ok" if eligible(row["line"]) else "over the gate"
            print(f"{tally(row['marks']):3d}  {len(row['line']):3d}  {row['line']}  {mark}")
        return SUCCESS
    draft, points, runner_up = front_runner(CANDIDATES)
    if draft is None:
        stderr.write("no eligible line\n")
        return PROBLEM
    if points <= runner_up:
        stderr.write("pick is not decisive\n")
        return PROBLEM
    entry = polish(draft)
    if not eligible(entry):
        stderr.write("polished line fails the gate\n")
        return PROBLEM
    _os.makedirs("/output", exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as handle:
        handle.write(entry)
    with open(OUT, "rb") as handle:
        saved = handle.read()
    if saved != entry.encode("utf-8"):
        stderr.write("written bytes differ from the entry\n")
        return PROBLEM
    stderr.write(f"picked from {len(CANDIDATES)} lines, score {points}, {len(entry)} chars\n")
    stderr.write(f"sha256: {sha256(entry.encode('utf-8')).hexdigest()}\n")
    stdout.write(entry + "\n")
    return SUCCESS


if __name__ == "__main__":
    raise SystemExit(run_entry())
