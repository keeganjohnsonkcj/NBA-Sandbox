# Product vision

## Umbrella vs first branch

| | **NBA Sandbox** | **Redraft Lab: 2020** |
|--|-----------------|------------------------|
| Role | Internal codename + **long-term platform vision** | **First MVP branch** / shippable product surface |
| Audience | Team / planning docs | End-user UI title |
| Build now? | Vision only — do not scaffold a multi-lab platform | **Yes** — sole implementation focus |

Redraft Lab: 2020 is **inside** NBA Sandbox, not a separate unrelated product. Future labs belong in roadmap / future-ideas only until this branch ships.

## Core vision (NBA Sandbox)

Let basketball-obsessed fans rewrite a historical moment and explore a credible alternate timeline—grounded in static historical facts, clear about assumptions, and transparent about speculation. No fake physics; no prediction theater.

Over time, that umbrella *may* hold multiple “labs.” **Today we only build one:** Redraft Lab: 2020.

## Emotional hook

“What if Minnesota took Ball? What if Golden State didn’t fall to Wiseman?”  
The first branch should feel like opening a front-office dossier on a universe that almost happened—curiosity first, scoreboard second.

## Target users

- Draft historians and “what if” fans
- Recreational analysts / podcast listeners
- Writers who want structured alternate-history narratives

## What this product is

- An **alternate timeline explorer** under the NBA Sandbox umbrella (dossier, not arcade)
- **Redraft Lab: 2020** as the first constrained Top 3 rewrite branch
- A pipeline of **scenario → deterministic diff → assumptions → deterministic mock report → directional five-year fallout dashboard**
- A system that labels **facts / assumptions / speculation**, with dossier prose through **2022–23** and standings fallout through **2024–25**

## What this product is not

- A fantasy sports clone
- A generic sports chatbot
- An arcade / video-game franchise sim
- A perfect prediction engine
- A full NBA season or player-development simulator
- An LLM-backed report product (runtime uses a deterministic mock only)
- Full GM mode (trades, free agency, cap sheets)
- A multi-lab platform shell in v1

## Competitive gap

Most “what if” content is unstructured opinion or opaque sim dumps. Few products combine fixed historical scaffolding, constrained rewrites, deterministic diffs, explicit labeling, and short franchise dossier notes (not scoreboards).

## Product principles

1. **Honesty over certainty**
2. **Separation of layers** — facts ≠ assumptions ≠ speculation
3. **One branch at a time** — ship Redraft Lab: 2020 before any other lab
4. **Fixed draft order** — rewrite who goes 1–3
5. **No simulation engine** — diffs + static data + assumptions + heuristic win-delta overlay
6. **Solo-builder pace**
7. **Dossier tone**
8. **Umbrella discipline** — NBA Sandbox stays the internal vision; UI and architecture stay focused on Redraft Lab: 2020; no premature platform infrastructure
