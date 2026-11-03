# C3: C2d + fixed few-shot examples

- **Date:** Nov 3, 2026
- **What changed from C2d:** 8 fixed examples appended (`eval/fewshot_examples_v1.json`,
  version `fewshot-v1`): real reviews outside the dev and test sets, labels drafted by Claude
  and approved by the owner. Three "verification, no signal → S1 + A1", one "shop signal →
  S1 only" contrast, two "shop problem + support → S7", one general complaint and one praise
  (both "no problem"). Prompt `classify-v4+fewshot-v1`, hash `723f7ec29cb8`.
- **Goal:** recall on "tag both when the system is unclear" (verification) and on S7.
- **Cost:** about $0.06 (examples add ~1,200 input tokens per review).

## Results (dev, vs C2d and the noise band)

| Metric | Noise band (C2a ×3) | C2d | C3 |
| --- | --- | ---: | ---: |
| Problem recall | 90–94% | 92% | 94% |
| Problem precision | 90–96% | 100% | 98% |
| Category recall | 80–84% | 85% | **79%** |
| Category precision | 87–90% | 91% | **83%** |
| Exact category match | 33–34 / 43–45 | 35 / 44 | 31 / 45 |

Category precision fell below the noise band; category recall fell to its bottom edge.

## Against the goal

- **Verification, no signal (8 reviews):** C3 tagged both on 6, the same count as C2d, but
  lost 1999701 and 2224204 while gaining 2352792. No net gain.
- **Shop support S7:** fixed 2362561 (was G1), but S7 was now added where the owner had
  none (1957738).
- **Side effects:** 7 reviews got worse vs 2 better. The model over-applied what the
  examples showed: "impossible to fill out for Puerto Rico residents" (2033062) became
  verification S1 + A1; "the usual sign-in issues" in a positive review (2307568) became a
  problem; a privacy remark (2304646) went to G3 instead of S8; a shop takedown (1979618)
  lost S2; "won't connect, won't verify" (2224204) lost S1 for A2.

## Reading

The examples did not improve the targeted recall and made category labels worse overall,
beyond the noise band. One run only; a re-run would confirm, but 7 worse vs 2 better and a
precision drop outside the band point the same way. The targeted problem was also smaller
than it looked: C2b and C2d already tagged both sides on 6 of the 8 no-signal verification
reviews.
