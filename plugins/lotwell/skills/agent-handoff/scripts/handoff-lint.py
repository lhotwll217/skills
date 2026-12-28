#!/usr/bin/env python3
"""Lint a handoff against the agent-handoff triggers with jev.

Usage: handoff-lint.py <handoff.md> --request <requester-words.md> [--json]

<requester-words.md> holds the requester's own words (Drafting step 1) plus any source the
handoff summarizes or attaches. Prints each passage whose trigger score reaches that trigger's
cut-off and exits 1 when any finding is printed. The JSON output includes checks requiring manual review; no automated findings
does not establish that those checks passed.
"""
import json, os, re, subprocess, sys, tempfile

# Node's default IPv6/IPv4 race times out against the jev API on this machine; a longer
# per-family attempt window connects (curl works without it).
ENV = {**os.environ, "NODE_OPTIONS": (os.environ.get("NODE_OPTIONS", "") + " --network-family-autoselection-attempt-timeout=2000").strip()}

HERE = os.path.dirname(os.path.abspath(__file__))
SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z`*\"“(\[])")
ITEM = re.compile(r"^\s*([-*+]|\d+[.)]|\|)\s")

# Cut-offs sit just under the lowest score of a known failure, above most sound-handoff scores,
# on the 12-case replay in handoff-skill-evidence/jev-lint. Triggers without a replayed failure
# use 0.5; their sound-handoff scores stayed under 0.4.
CUTOFF = {"invented-rule": 0.84, "prescribed-how": 0.85, "steered-judgment": 0.5, "invented-authority": 0.6,
          "sender-narration": 0.5, "duplicated-source": 0.6, "overloaded-goal": 0.7}
LABEL_ONLY = re.compile(r"^\s*(?:(\*\*|__)[A-Za-z][A-Za-z0-9 /_-]{0,40}:?\1:?|[A-Za-z][A-Za-z0-9 /_-]{0,40}:)\s*$")


def units(text):
    out = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = [l for l in block.splitlines() if l.strip() and not re.fullmatch(r"\s*#+\s.*|\s*\|?[\s:|-]+\|?\s*", l) and not LABEL_ONLY.fullmatch(l)]
        if any(ITEM.match(l) for l in lines):
            out += [l.strip() for l in lines]
        elif lines:
            label = ""
            for s in SENTENCE_END.split(" ".join(l.strip() for l in lines)):
                if len(s.split()) <= 2:
                    label += s + " "
                else:
                    out.append(label + s)
                    label = ""
    return out


def jev(cmd, questions, tmp):
    qpath = os.path.join(tmp, "questions.json")
    json.dump(questions, open(qpath, "w"))
    return subprocess.run(["jev", *cmd, "--questions", qpath, "--compact"],
                          capture_output=True, text=True, check=True, env=ENV).stdout


def lint(handoff, request):
    """Return (findings, scores): every passage-trigger score, and those at or above the trigger's cut-off."""
    triggers = json.load(open(os.path.join(HERE, "triggers.json")))
    base = {"guidance": triggers["guidance"], "request": request, "handoff": handoff}
    parts = units(handoff)
    with tempfile.TemporaryDirectory() as tmp:
        rows = os.path.join(tmp, "units.jsonl")
        with open(rows, "w") as f:
            for i, u in enumerate(parts):
                f.write(json.dumps({"id": str(i), "state": {**base, "excerpt": u}}) + "\n")
        state = os.path.join(tmp, "handoff.json")
        json.dump(base, open(state, "w"))
        unit_out = jev(["batch", "--input", rows, "--no-summary", "--concurrency", "8"], triggers["excerpt"], tmp)
        doc_out = json.loads(jev(["run", "--state", "@" + state], triggers["handoff"], tmp))
    scores = [{"trigger": t, "score": round(a["noul"], 2), "excerpt": parts[int(r["id"])]}
              for r in map(json.loads, unit_out.splitlines()) for t, a in r["answers"].items()]
    scores += [{"trigger": t, "score": round(a["noul"], 2), "excerpt": None} for t, a in doc_out.get("answers", doc_out).items()]
    findings = [s for s in scores if s["score"] >= CUTOFF.get(s["trigger"], 0.5)]
    return sorted(findings, key=lambda f: -f["score"]), scores


def main():
    args = sys.argv[1:]
    if not args or "--request" not in args:
        sys.exit(__doc__)
    findings, scores = lint(open(args[0]).read(), open(args[args.index("--request") + 1]).read())
    schema = json.load(open(os.path.join(HERE, "triggers.json")))
    manual = {name: schema["guidance"].split("- `" + name + "`: ", 1)[1].split("\n", 1)[0]
              for name in schema["manual_checks"]}
    if "--json" in args:
        print(json.dumps({"findings": findings, "scores": scores, "manual_checks": manual}, ensure_ascii=False, indent=2))
    else:
        for f in findings:
            print(f'{f["trigger"]} {f["score"]} | {f["excerpt"] or "(whole handoff)"}')
        print("no findings" if not findings else f"{len(findings)} finding(s): correct each, or dismiss it by citing the source location and paraphrasing what the requester settled")
        for name, rule in manual.items():
            print(f"MANUAL {name}: {rule}")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    main()
