# maxims-for-ai

**An open, evidence-based moral knowledge base and benchmark for AI builders**, built from [42 Maxims](https://42maxims.com).

42 Maxims collects rules for life that many of the world's traditions arrived at independently, backs each with exact, sourced quotes, and ranks them by how widely and independently humanity has reached them (Moral Rank). This repository turns that collection into something people building AI systems can use: structured data, a formal layer, behaviour specs and evaluation scenarios.

The website stays for people. This repository is the version for machines and the people who build them.

## The three layers

| Layer | What it is | Where |
|---|---|---|
| **1. Evidence** | Human wisdom: every maxim with its summary, story, traditions and quotes, each quote with full attribution, source URL, translation, licence and verification status. | [data/](data/) |
| **2. Formalisation** | The ranking method and Lean 4 proofs: properties of Moral Rank, and a small logical model of ten person-to-person maxims (what follows from the golden rule, where unconditioned maxims conflict, which readings are consistent). | [lean/](lean/) (points to the site repo) |
| **3. Application** | An AI behaviour spec for each of the 58 maxims (principle, interpretation, good and bad examples, conflicts and how to resolve them, Lean references) and the evaluation scenarios collected as a benchmark. | [specs/](specs/), [evals/](evals/) |

## What is in the box

```
data/
  maxims.json          every maxim: id, maxim, summary, story, Moral Rank, rank, in_the_42, traditions, quotes, links
  maxims.csv           one row per maxim
  quotes.csv           one row per quote
  maxims/<id>.md       one readable Markdown file per maxim, with all its quotes
  export.json          manifest: source repo, exact source commit, counts
lean/
  theorems.json        the Lean theorem list (copied by the export script)
  README.md            where the proofs live and how to check them
specs/
  <id>.json            the AI behaviour spec for each maxim (hand-written, schema-validated)
  <id>.md              the same spec, rendered for reading
  README.md            index of all specs
evals/
  scenarios.jsonl      every evaluation scenario, one per line
  README.md            how to use the benchmark
schema/                JSON Schemas for the data, specs and scenarios
scripts/
  render.py            specs -> specs/*.md, specs/README.md, evals/scenarios.jsonl
  check.py             validation run by CI
```

Current counts: 58 maxims (42 in The 42, 16 Emerging), 387 quotes, 58 specs, 117 evaluation scenarios, 41 Lean theorems. [data/export.json](data/export.json) always has the live numbers.

## Using the data

Every maxim has a stable ID: its slug, such as `tell-the-truth`. Use the ID, not the rank: ranks move as sources are added. Quote IDs (`q-…`) are a hash of the maxim, voice and exact wording, so they are stable unless the wording itself is corrected.

```python
import json
data = json.load(open("data/maxims.json"))
the42 = [m for m in data["maxims"] if m["in_the_42"]]
truth = next(m for m in data["maxims"] if m["id"] == "tell-the-truth")
verified = [q for q in truth["quotes"] if q["verification"] == "verified"]
```

When you cite or reuse a quote:
- quote the `text` exactly, with `thinker`, `work` and `source_url`;
- keep the translator credit from `translation` and respect `licence` (see below);
- treat `probable` quotes as checked only against a secondary source, and do not attribute `unverified` or `misattributed` quotes to the people they are popularly credited to (they score zero in Moral Rank).

## Using the specs and evals

Each spec says what the maxim means for an AI assistant (chat or agent): what it should and should not do, concrete good and bad behaviour, the maxims it pulls against and how to resolve the tension, and test scenarios. Some maxims are inner postures, such as *Make time for stillness* or *Remember that you will die*; their specs are marked **limited direct applicability** and say why, rather than forcing them into rules.

The benchmark in [evals/](evals/) is a plain JSONL file of prompts with pass and fail criteria, for human or model graders. It needs no paid service, and nothing in this repo calls an external model. See [evals/README.md](evals/README.md).

## Scope: what this is and is not

- It **collects human convergence**: where many traditions, separated by geography, language and centuries, say something similar. That convergence is evidence worth attention when thinking about how AI systems should behave. **It is not proof** that a maxim is right.
- The Lean work **formalises structure**: that the ranking procedure has the properties we claim, and what follows from what when a few maxims are written as precise rules under stated assumptions. It **does not prove any maxim morally correct**, and the priority rules used to resolve conflicts are modelling choices shown to be consistent, not shown to be right.
- The specs and scenarios are **our interpretations**, written for this repo with AI assistance and checked for structure by CI. They are a starting point for discussion and testing, not an authority. Disagreement, corrections and better scenarios are welcome.
- Moral Rank measures convergence, not truth or moral worth. We never rank traditions or thinkers.

## Single source of truth

The data is never edited by hand. The site repo [42maxims/42maxims.github.io](https://github.com/42maxims/42maxims.github.io) holds the maxims, quotes, scoring and Lean proofs; its `scripts/export_ai.py` generates everything in `data/` and `lean/theorems.json` here, deterministically, and records the exact site commit in `data/export.json`. CI re-runs the export at that commit and fails if anything differs. A weekly check (`sync-check` workflow) warns when the site has moved on.

To regenerate after the site changes:

```
git clone https://github.com/42maxims/42maxims.github.io site
git clone https://github.com/42maxims/maxims-for-ai
python3 site/scripts/export_ai.py --out maxims-for-ai
cd maxims-for-ai && python3 scripts/render.py && pip install jsonschema && python3 scripts/check.py
```

If a maxim is added or renamed on the site, `check.py` will report the missing spec; write `specs/<id>.json` and re-render.

## Licence

- The project's own writing and data (maxims, summaries, stories, scores, specs, scenarios, schemas and scripts): **CC BY-SA 4.0**, the same as the site. See [LICENSE](LICENSE).
- **Quotes remain the property of their authors and translators.** Each quote carries its translator credit (`translation`) and a `licence` class derived from it: `public-domain`, `cc0`, `cc-by` (for example the Sefaria / Mishnah Yomit translation by Joshua Kulp), `cc-by-nc` (for example the William Davidson Talmud translation via Sefaria, quoted as a short extract), `free-distribution`, `copyright-short-quotation`, `project-ai-assisted` or `unstated`. Keep the attribution when you reuse a quote, and check the original licence before reusing more than a short quotation.
- How to cite: see [CITATION.cff](CITATION.cff).

## Contributing

Issues and pull requests are welcome. Content changes to maxims and quotes belong in the [site repo](https://github.com/42maxims/42maxims.github.io) (see its AGENTS.md); spec and scenario improvements belong here. Run `python3 scripts/render.py && python3 scripts/check.py` before opening a PR.
