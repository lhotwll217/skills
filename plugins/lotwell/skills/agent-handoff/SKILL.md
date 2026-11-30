---
name: lotwell-agent-handoff
description: Draft or lint work sent to another agent or session. Use before delegation and when reviewing an existing handoff.
---

# Agent handoff

## Draft

1. Recover the requester’s original words, later corrections, and governing agreement. Search session history when needed. Done when you have the wording itself and resolvable source pointers, saved for the lint `--request` file. Do not paste those words as quotations in the handoff.
2. Write the handoff using the fields below. Supply concrete inputs the receiver needs from you. Done when the receiver can identify the assignment and its completion conditions.
3. Run the lint workflow below on the exact draft. Done when each finding and manual check has a source-grounded disposition.
4. Show the requester the exact handoff and lint results before sending that same text. When approval is required, wait for it.

## Handoff contract

Preserve every requested outcome, concrete input, and still-applicable correction. State them in plain language; do not quote the requester’s utterances in the handoff. Keep the receiver’s judgment independent: supply the cases to investigate, not a conclusion to confirm. Share your own findings after the independent result.

## Fields

Use **Goal** and **Completion Conditions** in every handoff. Add the other fields when relevant.

- **Goal:** the assignment and its concrete purpose, understandable from this field alone.
- **Completion Conditions:** observable outcomes that establish completion. Leave methods to the receiver unless the requester prescribed them.
- **Completion Proof:** how those outcomes will be checked.
- **Constraints:** only requirements from the requester or governing agreement. Cite each source as a pointer (session, message, file, or agreement), never as a quotation of the requester’s words. Never invent a rule, gate, or number. Preserve hard rules and the evidence required for any exception.
- **Context:** resolvable pointers to evidence, history, and artifacts. Point to sources rather than restating them; include background only if it changes the assignment, authority, or use of the result.
- **Local authority:** name consequential decisions still open for the requester to settle. Preserve existing authority rather than granting or closing decisions on the requester’s behalf.

## Lint

Save the handoff and the requester’s words, including governing requirements, as files. With `jev` configured and on PATH, run the script by its path inside this skill’s directory. Stay in your working directory; a later delegation starts wherever you are.

```sh
python3 <this skill’s directory>/scripts/handoff-lint.py <handoff.md> --request <requester-words.md> --json
```

Review the returned candidates and manual checks against the sources. For each confirmed defect, quote the wording or name the omission, explain how it changes the work, and correct it; dismiss a false alarm only with the requester’s wording that settles it; your own reasoning does not. Mark unavailable evidence unverified. Rerun after edits and show the final output with each disposition. A result is complete when every candidate and manual check is accounted for; an empty findings list alone is insufficient.

The JEV schema in `scripts/triggers.json` owns the evaluation criteria. The receiver uses the `lotwell-align` skill to confirm its understanding.
