# Reviewed lint and approval

1. Draft the brief using the skill’s fields. Save it and the requester’s exact words, corrections, and governing requirements in separate files.
2. Run the sibling lint script with `jev` on PATH.

   ```sh
   python3 /path/to/agent-handoff/scripts/handoff-lint.py <handoff.md> --request <requester-words.md> --json
   ```

3. Resolve every candidate and manual check against the sources. For a defect, identify the wording or omission, explain its effect, and correct it. For a false alarm, cite where the requester settled the point and paraphrase it. Mark unavailable evidence unverified. Rerun on the edited text.
4. Save the final lint JSON. In your assistant message, print the exact linted brief verbatim, a compact list of flagged findings and their dispositions, and the path to the saved lint JSON. Wait for explicit approval of that exact brief, then dispatch it unchanged.
