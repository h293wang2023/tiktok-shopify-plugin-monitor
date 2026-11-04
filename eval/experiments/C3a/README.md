# C3a: C2d + 4 fixed few-shot examples

- **Date:** Nov 3, 2026
- **What changed from C2d:** 4 examples appended (`eval/fewshot_examples_v2.json`, owner kept
  examples 1, 4, 5, 6 of `fewshot-v1`: one "verification, no signal → S1 + A1", one "shop
  signal → S1 only" with shop support, two "shop problem + support → S7"). No "no problem"
  examples. Prompt `classify-v4+fewshot-v2`.
- **Cost:** about $0.06.

## Results (dev)

| Metric | Noise band | C2d | C3 (8 examples) | C3a (4 examples) |
| --- | --- | ---: | ---: | ---: |
| Problem recall | 90–94% | 92% | 94% | 94% |
| Problem precision | 90–96% | 100% | 98% | 100% |
| Category recall | 80–84% | 85% | 79% | 80% |
| Category precision | 87–90% | 91% | 83% | 89% |

By area (recall / precision): TikTok Shop 84% / 92% (C2d 84% / 100%); General & app setup
73% / 83% (C2d 85% / 80%); Marketing unchanged.

## What the examples did

- **Helped:** S7 recall 71% → 86% (2362561 fixed: support next to a mapping problem now S7).
- **Pattern-matching side effects:** reviews that resemble an example took the example's
  labels. 1979618 (approved, then taken down, support only a bot) took example 4's S1 + S7
  and lost S2 in both C3 and C3a; 2304646 ("approved my store, then deactivated") gained S1;
  S7 was added where support is only mentioned (1957738) or is about an unclear-system
  verification (2216256, owner G1).
- **Against the goal:** A1 recall fell to 64%. With only one "tag both" example left, two
  no-signal verification reviews lost A1 (1999701 → G1 only; 2248767 → S1 + A2).
- 3 of the 7 reviews that got worse in C3 were correct again in C3a (2130484, 2224204,
  2307568), consistent with those C3 errors being noise.

## Reading

Category recall (the owner's priority) is lower than C2d (80% vs 85%); category precision
is back inside the noise band. Examples fixed one targeted error but caused the model to copy
example labels onto similar-looking reviews. Neither example set beats C2d.
