#!/usr/bin/env python3
"""Read-only audit of Claude Code skills. Standard library only, writes no files.

Usage: skill_audit.py [--root DIR ...] [--json] [--similarity 0.2] [--max-pairs 30]
Exit codes: 0 = audit ran (findings do not change it), 2 = bad arguments or no root exists.
"""
import argparse
import json
import math
import os
import re
import sys
from collections import Counter, defaultdict

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
KEY_RE = re.compile(r"^([A-Za-z0-9_.-]+)[ \t]*:(?:[ \t]+(.*)|[ \t]*)$")
BLOCK_RE = re.compile(r"^([>|])([+-]?\d?|\d[+-])[ \t]*(#.*)?$")
# Bounded quantifiers keep matching linear on hostile input; targets may hold balanced parentheses.
LINK_RE = re.compile(r"\[[^\]]{0,200}\]\(\s{0,20}(<[^>\n]{0,500}>|(?:[^()\s]|\([^()\s]{0,200}\)){1,500})"
                     r"(?:\s{1,20}(?:\"[^\"\n]{0,300}\"|'[^'\n]{0,300}'))?\s{0,20}\)")
FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
PLACEHOLDERS = {"url", "link", "path", "file", "target"}
SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
CTRL_RE = re.compile(r"[\x00-\x1f\x7f-\x9f]")
TOKEN_RE = re.compile(r"[^\W\d_]{3,}")
STOP = set("""the and for with that this from are was were been being have has had not but can will would should
could may might must shall you your yours our ours their its they them these those then than into onto over
under about also any all each such only own same other more most some use used uses using when where which
while who whom what why how there here out off per via let get got der die das den dem des ein eine einen
einem einer eines und oder aber nicht mit von für fuer auf ist sind war waren wird werden wurde wurden hat
haben hatte kann können koennen soll sollen muss müssen auch als wie wenn dass daß bei nach aus zum zur
über ueber nur noch sich sie wir ihr ihre ihren zu im am an in es""".split())
MAX_DESC = 1024
MAX_NAME = 64
MAX_LINES = 500


def clean(text, limit=100):
    """Printable form of an untrusted string: control characters replaced, length capped."""
    text = CTRL_RE.sub("?", str(text))
    return text if len(text) <= limit else text[:limit] + "..."


def _quoted(text):
    text = re.sub(r"[ \t]*\n\s*", " ", text)  # multi-line quoted scalars fold to spaces
    q, out, i = text[0], [], 1
    esc = {"n": "\n", "t": "\t", "r": "\r", "0": "\0"}
    while i < len(text):
        c = text[i]
        if q == "'" and c == "'":
            if text[i + 1:i + 2] == "'":
                out.append("'")
                i += 2
                continue
            break
        if q == '"' and c == "\\" and i + 1 < len(text):
            out.append(esc.get(text[i + 1], text[i + 1]))
            i += 2
            continue
        if q == '"' and c == '"':
            break
        out.append(c)
        i += 1
    return "".join(out)


def _block(style, cont):
    body = [l.rstrip() for l in cont]
    indents = [len(l) - len(l.lstrip()) for l in body if l.strip()]
    ind = min(indents) if indents else 0
    body = [l[ind:] if l.strip() else "" for l in body]
    if style == "|":
        text = "\n".join(body)
    else:  # folded: lines join with spaces, a blank line is a newline
        text, para = "", []
        for l in body + [""]:
            if l:
                para.append(l)
            else:
                text += (" ".join(para) + "\n") if para else "\n"
                para = []
    return text.strip("\n")


def _scalar(rest, cont):
    rest = rest.strip()
    m = BLOCK_RE.match(rest)
    if m:
        return _block(m.group(1), cont)
    if rest[:1] in ("'", '"'):
        return _quoted("\n".join([rest] + cont))
    parts = [rest] + [c.strip() for c in cont if c.strip()]
    parts = [re.sub(r"(^|\s)#.*$", "", p).strip() for p in parts]
    return " ".join(p for p in parts if p)


def parse_frontmatter(text):
    """Return None without frontmatter, else a dict with the keys name and description (when present)."""
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if not lines or lines[0].rstrip() != "---":
        return None, 0
    end = next((i for i in range(1, len(lines)) if lines[i].rstrip() in ("---", "...")), None)
    if end is None:
        return None, 0
    fm, i, found = lines[1:end], 0, {}
    while i < len(fm):
        m = KEY_RE.match(fm[i])
        j = i + 1
        while j < len(fm) and (not fm[j].strip() or fm[j][0] in " \t"):
            j += 1
        if m and m.group(1) in ("name", "description", "disable-model-invocation") and m.group(1) not in found:
            found[m.group(1)] = _scalar(m.group(2) or "", fm[i + 1:j])
        i = j
    return found, end + 1


def strip_code(body):
    """Blank out fenced code (fence character and length respected) and inline code spans."""
    out, fence = [], None
    for line in body.split("\n"):
        if fence:
            m = FENCE_RE.match(line)
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) and not m.group(2).strip():
                fence = None
            continue
        m = FENCE_RE.match(line)
        if m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
            fence = m.group(1)
            continue
        runs = [(m.start(), m.end()) for m in re.finditer(r"`+", line)]
        if runs:
            keep, pos, i = [], 0, 0
            while i < len(runs):
                k = runs[i][1] - runs[i][0]
                j = next((j for j in range(i + 1, len(runs)) if runs[j][1] - runs[j][0] == k), None)
                if j is None:
                    i += 1
                    continue
                keep.append(line[pos:runs[i][0]])
                pos, i = runs[j][1], j + 1
            line = " ".join(keep + [line[pos:]])
        out.append(line)
    return "\n".join(out)


def body_links(body):
    for m in LINK_RE.finditer(strip_code(body)):
        t = m.group(1).strip("<>").strip()
        if not t or t[0] in "#/~" or SCHEME_RE.match(t) or re.search(r"[<{$]", t):
            continue
        if t.lower() in PLACEHOLDERS:
            continue
        yield t


def link_broken(skill_dir, target):
    from urllib.parse import unquote
    path = unquote(re.split(r"[#?]", target)[0])
    return bool(path) and not os.path.exists(os.path.join(skill_dir, path))


def scan_root(root, skills, findings, seen):
    try:
        entries = sorted(e for e in os.listdir(root) if not e.startswith("."))
    except OSError:
        findings.append({"skill": "(root)", "path": clean(root), "code": "UNREADABLE", "detail": "cannot list root"})
        return
    for entry in entries:
        path = os.path.join(root, entry)
        base = {"skill": clean(entry), "path": clean(path)}

        def add(code, detail=""):
            findings.append(dict(base, code=code, detail=clean(detail, 200)))

        if os.path.islink(path) and not os.path.exists(path):
            add("BROKEN_LINK", "dangling symlink")
            continue
        if not os.path.isdir(path):
            continue
        real = os.path.realpath(path)
        if real in seen:
            continue
        seen.add(real)
        md = os.path.join(path, "SKILL.md")
        if os.path.islink(md) and not os.path.exists(md):
            add("BROKEN_LINK", "dangling symlink: SKILL.md")
            continue
        if not os.path.isfile(md):
            add("NO_SKILL_MD")
            continue
        try:
            with open(md, "rb") as fh:
                text = fh.read().decode("utf-8-sig")
        except (OSError, UnicodeDecodeError) as exc:
            add("UNREADABLE", type(exc).__name__)
            continue
        fm, body_start = parse_frontmatter(text)
        lines = text.splitlines()
        name = desc = ""
        if fm is None:
            add("NO_FRONTMATTER")
        else:
            name, desc = fm.get("name", ""), fm.get("description", "")
            if not name:
                add("NO_NAME")
            else:
                if name != entry:
                    add("NAME_MISMATCH", "name %s, folder %s" % (clean(name), clean(entry)))
                if not NAME_RE.match(name) or len(name) > MAX_NAME:
                    add("NAME_INVALID", clean(name))
            if not desc:
                add("NO_DESCRIPTION")
            elif len(desc) > MAX_DESC:
                add("DESCRIPTION_TOO_LONG", "%d characters" % len(desc))
        for target in sorted(set(body_links("\n".join(lines[body_start:])))):
            if link_broken(path, target):
                add("BROKEN_LINK", target)
        if len(lines) > MAX_LINES:
            add("BODY_LONG", "%d lines" % len(lines))
        skills.append({"folder": clean(entry), "path": clean(path), "name": clean(name), "raw_name": name,
                       "description": desc, "description_chars": len(desc),
                       "manual_only": (fm or {}).get("disable-model-invocation", "").strip().lower() == "true", "lines": len(lines),
                       "words": len(text.split())})


def tokens(text):
    return [t for t in TOKEN_RE.findall(text.lower()) if t not in STOP]


def overlaps(skills, threshold):
    docs = [(s, Counter(tokens(s["description"]))) for s in skills if s["description"]]
    df = Counter(t for _, c in docs for t in c)
    n = len(docs)
    vecs = []
    for s, c in docs:
        v = {t: k * (math.log((1 + n) / (1 + df[t])) + 1) for t, k in c.items()}
        norm = math.sqrt(sum(x * x for x in v.values()))
        vecs.append((s, v, norm))
    n = sum(1 for _, _, norm in vecs if norm)
    pairs = []
    for i in range(len(vecs)):
        for j in range(i + 1, len(vecs)):
            (a, va, na), (b, vb, nb) = vecs[i], vecs[j]
            if not na or not nb:
                continue
            score = round(sum(x * vb.get(t, 0) for t, x in va.items()) / (na * nb), 4)
            if score >= threshold:
                x, y = sorted([a, b], key=lambda s: (s["folder"], s["path"]))
                pairs.append({"a": x["folder"], "b": y["folder"], "score": score,
                              "a_path": x["path"], "b_path": y["path"]})
    pairs.sort(key=lambda p: (-p["score"], p["a"], p["b"], p["a_path"], p["b_path"]))
    return pairs, n * (n - 1) // 2


def audit(roots, threshold, max_pairs):
    skills, findings, seen = [], [], set()
    for root in roots:
        scan_root(root, skills, findings, seen)
    by_name = defaultdict(list)
    for s in skills:
        if s["raw_name"]:
            by_name[s["raw_name"]].append(s)
    for group in by_name.values():
        for s in group if len(group) > 1 else []:
            others = ", ".join(clean(o["path"]) for o in group if o is not s)
            findings.append({"skill": s["folder"], "path": s["path"], "code": "DUPLICATE_NAME",
                             "detail": clean("also at " + others, 200)})
    findings.sort(key=lambda f: (f["code"], f["path"], f["detail"]))
    pairs, possible = overlaps(skills, threshold)
    shown = pairs[:max_pairs]
    longest = sorted(skills, key=lambda s: (-s["description_chars"], s["folder"], s["path"]))[:10]
    summary = {
        "roots": [clean(r) for r in roots],
        "skills": len(skills),
        "description_chars_total": sum(s["description_chars"] for s in skills),
        "description_chars_offered": sum(s["description_chars"] for s in skills if not s["manual_only"]),
        "skills_manual_only": sum(1 for s in skills if s["manual_only"]),
        "longest_descriptions": [{"skill": s["folder"], "chars": s["description_chars"]} for s in longest],
        "skill_md_words": sum(s["words"] for s in skills),
        "findings": len(findings),
        "overlap_pairs_possible": possible,
        "overlap_pairs_total": len(pairs),
        "overlap_pairs_shown": len(shown),
        "overlap_pairs_cut_off": len(pairs) - len(shown),
    }
    public = [{k: s[k] for k in ("folder", "path", "name", "description_chars", "manual_only", "lines", "words")} for s in skills]
    return {"summary": summary, "skills": public, "findings": findings, "overlaps": shown}


def render(report, threshold):
    s = report["summary"]
    out = ["# Skill audit", "", "## Summary", "",
           "- Roots: " + ", ".join("`%s`" % r for r in s["roots"]),
           "- Skills: %d" % s["skills"],
           "- Description characters offered to the model in every session (%d manual-only skills excluded): %d"
           % (s["skills_manual_only"], s["description_chars_offered"]),
           "- Description characters of all skills: %d" % s["description_chars_total"],
           "- SKILL.md words in total (bodies load only on use): %d" % s["skill_md_words"],
           "- Findings: %d" % s["findings"], "", "### Longest descriptions", ""]
    out += ["- %s: %d" % (d["skill"], d["chars"]) for d in s["longest_descriptions"]] or ["- none"]
    out += ["", "## Findings", ""]
    out += ["- %s `%s`%s (%s)" % (f["code"], f["skill"], ": " + f["detail"] if f["detail"] else "", f["path"])
            for f in report["findings"]] or ["- none"]
    out += ["", "## Overlaps (similarity >= %s)" % threshold, "",
            "%d of %d possible pairs at or above the threshold, %d shown" % (
                s["overlap_pairs_total"], s["overlap_pairs_possible"], s["overlap_pairs_shown"]), ""]
    out += ["- %.3f `%s` / `%s`" % (p["score"], p["a"], p["b"]) for p in report["overlaps"]] or ["- none"]
    if s["overlap_pairs_cut_off"]:
        out.append("- %d more pair(s) cut off by --max-pairs (%d found in total)" % (s["overlap_pairs_cut_off"], s["overlap_pairs_total"]))
    return "\n".join(out) + "\n"


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Read-only audit of Claude Code skills.")
    ap.add_argument("--root", action="append", metavar="DIR", help="skills directory (repeatable)")
    ap.add_argument("--json", action="store_true", help="print one JSON object")
    ap.add_argument("--similarity", type=float, default=0.2, help="overlap threshold, 0 to 1 (default 0.2)")
    ap.add_argument("--max-pairs", type=int, default=30, help="maximum overlap pairs shown (default 30)")
    args = ap.parse_args(argv)
    if not 0 <= args.similarity <= 1 or args.max_pairs < 0:
        ap.error("--similarity must be within 0..1 and --max-pairs must not be negative")
    roots = args.root or [os.path.join(os.environ.get("CLAUDE_DIR") or os.path.expanduser("~/.claude"), "skills")]
    roots = [os.path.abspath(os.path.expanduser(r)) for r in roots]
    existing = [r for r in roots if os.path.isdir(r)]
    for r in roots:
        if r not in existing:
            print("skill_audit: root does not exist: %s" % clean(r), file=sys.stderr)
    if not existing:
        return 2
    report = audit(existing, args.similarity, args.max_pairs)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=False))
    else:
        sys.stdout.write(render(report, args.similarity))
    return 0


if __name__ == "__main__":
    sys.exit(main())
