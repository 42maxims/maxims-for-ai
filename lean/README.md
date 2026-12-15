# Lean formalisation

The Lean 4 proofs live in the site repo, not here, so there is one copy to maintain:
**[42maxims/42maxims.github.io/lean](https://github.com/42maxims/42maxims.github.io/tree/master/lean)**. A plain-language list is on the site at [42maxims.com/formal/](https://42maxims.com/formal/).

`theorems.json` in this folder is a byte-for-byte copy of the site's `lean/theorems.json`, written by the site's `scripts/export_ai.py`. Each entry has the theorem `name`, its `file` in the site repo, its `kind` (property, counterexample, derivation, limit, conflict, consistency), a plain-English `statement`, the bridging `assumptions` it needs and the `maxims` it concerns. Spec `lean_refs` must name theorems in this file; `scripts/check.py` enforces that.

What is covered:
- **Part A, the ranking:** the Moral Rank procedure, proved to stay in 0–100, to give a total, deterministic order and to pick exactly the top qualifying maxims as The 42; plus a proved counterexample showing that adding a quote *can* lower a score through the shared-ancestry discount. A differential test checks the Lean model against the site's Python scoring on the real data.
- **Part B, ten person-to-person maxims:** golden-rule, tell-the-truth, dont-backbite, do-no-harm, keep-your-word, overcome-hatred-with-love, guard-your-tongue, forgiveness, justice and defend-the-vulnerable. Derivations from the golden rule hold only with stated bridging assumptions (and the golden rule alone is proved to entail none of them); unconditioned readings of some maxims are proved to conflict; the site's wording and a stated priority are proved consistent.

These proofs check logical structure, not moral truth. To check them yourself:

```
git clone https://github.com/42maxims/42maxims.github.io && cd 42maxims.github.io/lean
lake exe cache get && lake build && lake env lean Audit.lean
```
