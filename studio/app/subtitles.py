"""Caption timing and SRT helpers extracted from studio/app/agents/edit.py."""
import re,math
FPS=30
def split_two(words, max_chars):
    """Best place to break a cue into two lines: balanced, after punctuation if possible."""
    if len(" ".join(words)) <= max_chars:
        return [" ".join(words)]
    best, best_score = None, None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        if len(a) > max_chars or len(b) > max_chars:
            continue
        score = abs(len(a) - len(b)) - (6 if re.search(r"[,;:.]$", words[i - 1]) else 0)
        if best_score is None or score < best_score:
            best, best_score = [a, b], score
    return best


def partition(words, max_chars):
    """Split one narration line into the fewest cues that each fit two lines, with balanced lengths
    (so no cue is left holding a single word)."""
    texts = [w["text"] for w in words]
    n = len(texts)
    for k in range(1, n + 1):
        best = None
        def walk(i, parts, worst):
            nonlocal best
            if len(parts) == k - 1:
                if split_two(texts[i:], max_chars) is None:
                    return
                sizes = [len(" ".join(texts[a:b])) for a, b in zip([0] + parts, parts + [n])]
                score = max(sizes) - min(sizes) - 4 * sum(bool(re.search(r"[,;:.?!]$", texts[b - 1])) for b in parts)
                if best is None or score < best[0]:
                    best = (score, list(parts))
                return
            for j in range(i + 1, n):
                if split_two(texts[i:j], max_chars) is None:
                    break
                walk(j, parts + [j], worst)
        walk(0, [], 0)
        if best:
            bounds = [0] + best[1] + [n]
            return [words[a:b] for a, b in zip(bounds, bounds[1:])]
    return [[w] for w in words]


def cues_for(narration, max_chars=22, fps=FPS):
    cues = []
    for ln in narration["lines"]:
        cues.extend(partition(ln["words"], max_chars))
    out = []
    for i, chunk in enumerate(cues):
        start = chunk[0]["start"]
        end = chunk[-1]["end"] + 0.15
        nxt = cues[i + 1][0]["start"] if i + 1 < len(cues) else None
        if nxt is not None and (nxt - end < 0.5 or end > nxt):
            end = nxt
        lines = split_two([w["text"] for w in chunk], max_chars) or [" ".join(w["text"] for w in chunk)]
        out.append({"from": int(math.floor(start * fps)), "to": int(math.ceil(end * fps)), "start": round(start, 3),
                    "end": round(end, 3), "lines": lines,
                    "words": [{"text": w["text"], "start": w["start"], "end": w["end"]} for w in chunk]})
    return out


def srt_time(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def srt(cues):
    return "\n".join(f"{i + 1}\n{srt_time(c['start'])} --> {srt_time(c['end'])}\n" + "\n".join(c["lines"]) + "\n"
                     for i, c in enumerate(cues))


