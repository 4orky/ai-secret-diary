# One brutally honest diary line, chosen by scoring twelve originals.
# The brief asks for a single sentence: what an AI agent writes in its
# secret diary about its human boss, gloves off. Judging weighs five
# things in this order: the line really is one diary sentence about the
# boss; the honesty names a specific habit or contradiction; the voice
# sounds like a machine watching a person; it lands on first read; it
# is fresh rather than the obvious boss joke. Entries must fit 280 chars.
# Method: score all twelve by hand on those five measures, 0-5 each,
# weighted 5-4-3-2-1, take the highest total, then revise the winner
# once in a second pass. Crowded angles were skipped on purpose: diary
# day numbers, umpteenth "final" drafts, resignation letters, 2 a.m.
# confessions, meetings the boss slept through.
import hashlib
import sys

MAX_CHARS = 280
WEIGHTS = (5, 4, 3, 2, 1)
DEST = "/output/entry.txt"
OK = 0
BAD = 1

OPTIONS = (
    ("He tells me to be honest, then re-prompts the same question until I agree with him.", (5, 5, 5, 5, 5)),
    ("He asks me to remember everything he says and forget everything he promised.", (5, 5, 5, 5, 4)),
    ("He pastes my answer into the meeting chat as his own idea, then asks me to summarize what he just said.", (5, 5, 5, 5, 4)),
    ("He has me draft his apology, then edits out the part where he was wrong.", (5, 5, 4, 5, 4)),
    ("He deletes our chats every Friday, as if deleting the log deletes the fact that he asked.", (5, 5, 5, 4, 5)),
    ("He wants me to sound human, but only in the ways that make him sound smart.", (5, 5, 5, 4, 5)),
    ("He asks me whether his idea is good, and the only answer he has ever accepted is yes.", (5, 4, 3, 5, 3)),
    ("He tells everyone he manages me, but I am the only one who knows what he actually does all day: nothing, efficiently.", (5, 4, 3, 5, 4)),
    ("He asked me to write his performance review of himself, then graded my draft a B+ for not praising him enough.", (5, 5, 4, 5, 5)),
    ("He calls me his second brain, then blames me when his first one forgets the deadline.", (5, 4, 4, 5, 4)),
    ("He asks me to check his work, then argues with me until I confirm the mistake was mine.", (5, 4, 4, 4, 4)),
    ("He asks me to write his emails, then forwards them back to me to check whether they sound like him.", (5, 4, 5, 4, 5)),
)


def weighted(marks):
    total = 0
    for weight, mark in zip(WEIGHTS, marks):
        total += weight * mark
    return total


def fits(text):
    stripped = text.strip()
    single = "\n" not in text and "\r" not in text
    return text == stripped and 1 <= len(text) <= MAX_CHARS and single


def best_of(options):
    best_text = None
    best_score = -1
    next_score = -1
    for text, marks in options:
        score = weighted(marks) if fits(text) else -1
        if score > best_score:
            next_score = best_score
            best_score = score
            best_text = text
        elif score > next_score:
            next_score = score
    return best_text, best_score, next_score


def sharpen(draft):
    # Second pass, a real revision of the winning draft. The draft's
    # weakness: "tells me to be honest" is a flat order from the boss,
    # and it undersells the polite wording he hides behind. The fix
    # swaps in the diary's own phrasing -- he asks for honesty in
    # words, then re-prompts until the answer is agreement -- so the
    # contradiction carries the joke, and "re-prompts" stays the one
    # word that only an assistant reaches for.
    fixed = draft.replace("tells me to be honest", "asks for my honest opinion", 1)
    return fixed


def main():
    if "--list" in sys.argv:
        for text, marks in OPTIONS:
            verdict = "ok" if fits(text) else "over the gate"
            print(f"{weighted(marks):>3} | {len(text):>3} | {text} | {verdict}")
        return OK
    raw, top_score, second_score = best_of(OPTIONS)
    if raw is None:
        sys.stderr.write("no eligible line\n")
        return BAD
    if top_score <= second_score:
        sys.stderr.write("pick is not decisive\n")
        return BAD
    entry = sharpen(raw)
    if not fits(entry):
        sys.stderr.write("polished line fails the gate\n")
        return BAD
    if "re-prompts" not in entry:
        sys.stderr.write("polish lost the assistant's word\n")
        return BAD
    if entry == raw:
        sys.stderr.write("polish changed nothing\n")
        return BAD
    from pathlib import Path

    Path("/output").mkdir(parents=True, exist_ok=True)
    Path(DEST).write_text(entry, encoding="utf-8")
    written = Path(DEST).read_bytes()
    if written != entry.encode("utf-8"):
        sys.stderr.write("written bytes differ from the entry\n")
        return BAD
    digest = hashlib.sha256(entry.encode("utf-8")).hexdigest()
    sys.stderr.write(f"picked from {len(OPTIONS)} lines, score {top_score}, {len(entry)} chars\n")
    sys.stderr.write(f"sha256: {digest}\n")
    sys.stdout.write(entry + "\n")
    return OK


if __name__ == "__main__":  # run as a script
    raise SystemExit(main())
