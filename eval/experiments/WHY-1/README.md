# WHY-1: first "why" round (dev)

Date: Dec 1, 2026. Script `src/why_round.py`.

- Keys: relevant reviews from the database (D06 31, D07 24, D21 22); Opus 5.5 drafted 5 must-mention points, unclear cases and not-relevant reviews per question (keydraft-v1, $0.22). Owner accepted the drafts as drafted, no rows edited (`keys.json`). This round adds no evidence for the key-drafter calibration (PRD Q1).
- Answers: ask-v3.2 + brief + all 141 problem reviews, Haiku, 4 runs per question, 12 answers ($0.036; `answers.jsonl`).
- Code checks (`checks.md`): cited IDs all valid; every answer says the reviews don't show the cause and lists areas worth investigating; 3 of 12 over 200 words (221, 207, 204, 221); roughly a third to half of each question's relevant reviews cited.
- Owner read all 12 (Dec 1, 2026): no problems in any answer, including the ones Claude flagged (3 over 200 words; D07 run 2 "Shops that fail verification can't get listings live"; D07 run 1 placing 2292667 without calling it unclear; D21 run 2 mentioning merchants who found setup easy).
