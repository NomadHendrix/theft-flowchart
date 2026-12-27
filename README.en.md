# Theft Flowchart (Decision-Model-Driven Thought Experiment)

Japanese: [README.md](README.md)

## What This Is

A small, stdlib-only Python thought experiment that expresses the doctrinal evaluation order of Japanese Penal Code Article 235 (theft / 窃盗罪) as a flowchart. At each branch, a decision model (`jev` CLI or a local Nemotron Decision `/v1/systemone` server) estimates the probability that the facts satisfy that legal element. Borderline branches are flagged as **contested** ("争いあり") with statutory/case citations and the alternative path. This tool never outputs a verdict ("guilty" / "not guilty").

## Not Legal Advice

Do not use this for real cases or legal consultation. Statutory text reflects Japanese Penal Code provisions as of 2026-11-27 (including 拘禁刑 effective 2025-06-01). Case citations are brief summaries, not exhaustive legal analysis.

## Privacy Notice

`run --live` and `batch --live` send the fact text to Jev's external API. Use fictional facts only—never enter real names, addresses, contact details, or real incidents. With local inference (`--nemotron`), fact text stays on `127.0.0.1` and is never sent to an external API.

## How It Works

- `flowchart.json` is the single source of truth (18 question nodes, 18 terminal/exit nodes, 11 verified statute/case sources).
- Thresholds: `yes_min = 0.75`, `no_max = 0.25`; probabilities strictly in between are marked **contested**, follow `if_contested`, and record the opposite branch as `alternative` (or `alternative_flag` when both branches share a target node, such as attempt or diminished capacity).
- `run` evaluates a single case and prints a Japanese report (`--json` for JSON).
- `batch` evaluates `cases/*.json` (9 fictional cases) and reports exact-match rate, terminal-match rate, contested count, and mismatches.

See [README.md](README.md) for the Mermaid flowchart and full verified citation table, and [REFERENCES.md](REFERENCES.md) for prior work (法律論理流れ図, PROLEG, Herrmann & Breitinger 2026, von Cossel 2026 Rulemapping).

## Empirical Observations

### Jev (`--live`, 2026-11-27)
Running `c02` (bag left on a park bench) once with `--live` yielded `p = 0.75` on `possessed_by_other`, right on the `yes_min` boundary—so it resolved as "yes" rather than the stub's expected "contested". Thresholds were intentionally not tuned to fit that single run.

### Local Nemotron Decision (`--nemotron`, 2026-12-27)
Running all 9 cases with `batch --nemotron` against local `llama-server` (`NVIDIA-Nemotron-3.5-Decision-8B-Q4_K_M`, Metal GPU offload, `--ctx-size 4096`) finished in **2m 25s** with 0 errors:

- **Match rate:** Exact match **6/9 (66.7%)**, terminal match **7/9 (77.8%)**, contested detected **0**. Matched: `c01` (`T_THEFT`), `c03` (`X_254`), `c05` (`T_EXEMPT`), `c06` (`X_246`), `c07` (`T_THEFT`), `c08` (`T_UNDER14`).
- **Question wording effect:** Initially `c05` and `c09` (both involving cash, "現金1万円") exited at node 1 (`zaibutsu`, `p ≈ 0.16` → `T_NOT_ZAIBUTSU`). Explicitly noting that physical cash (bills/coins) is a tangible object fixed `c05` (`T_EXEMPT`).
- **Remaining 8B model limits:**
  - `c09` (mixed kinship): the 8B model missed the universal quantifier ("with *both* owner and possessor") on `relative_close` (`p = 0.99`), routing to `T_EXEMPT` instead of `T_KIN_MIXED`.
  - `c02` (`possessed_by_other = 0.94`) and `c04` (`exclusion_intent = 0.12`): 8B probabilities polarized near 0/1 and missed the `[0.25, 0.75]` contested band. Thresholds were left unchanged.
- **Execution speed:** Default lazy single-node walking over HTTP keep-alive was up to ~4× faster on early-exit cases than upfront `--nemotron-batch` (e.g., `c03` 5 nodes: `5.5s` vs `21.6s`).

## Limitations

- Does not cover abandonment of attempt (art. 43 proviso), complicity, multiplicity of offenses, expectation of lawful conduct, awareness of illegality, or sentencing.
- Does not model doctrinal disputes over art. 242 (title vs. possession theories).
- Probabilities are model estimates, not judicial holdings; contested thresholds are arbitrary; independent per-node queries do not guarantee cross-node logical consistency.
- Mixed kinship cases (art. 244(1) vs. 244(2) across owner and possessor) route to an explicit unresolved terminal (`T_KIN_MIXED`).

## Verification

```bash
python3 -m py_compile theft_flow.py tests/test_theft_flow.py
python3 theft_flow.py validate
python3 theft_flow.py readme --check
python3 theft_flow.py batch --stub
python3 -m unittest discover -s tests -v
```

With a local Nemotron Decision `/v1/systemone` server (default port `18947`, override via `THEFT_NEMOTRON_PORT` or `--nemotron-port`):

```bash
python3 theft_flow.py run --nemotron cases/c02_bench.json
python3 theft_flow.py batch --nemotron
```

With external `jev` CLI (fictional facts only):

```bash
python3 theft_flow.py run --live cases/c02_bench.json
```

## Agent Setup Prompt

> Copy-paste this into Cursor, Antigravity, Codex, or OpenCode to work on this repository:

```text
You are working in the theft-flowchart repository (Python stdlib only). Before making edits:
1. Read README.md (and README.en.md) and run `python3 theft_flow.py validate && python3 theft_flow.py readme --check && python3 -m unittest discover -s tests -v` to establish a clean baseline.
2. Keep diffs minimal, preserve Python stdlib-only imports (tests enforce an import allowlist), and do not edit PLAN.md, REFERENCES.md, or README generated blocks (mermaid/sources) manually.
3. Never commit secrets, personal data, or machine-specific home-directory paths, and never add unverified legal citations or tune thresholds to overfit single runs.
4. After edits, re-run all verification commands and report exact output. If you edit Japanese text in README.md, polish and verify it with yomiyasu before finishing.
```

## License

All code, text, and data in this repository are dedicated to the public domain under **CC0 1.0 Universal** ([LICENSE](LICENSE)). Statutory texts and court decisions are not subject to copyright under Article 13 of the Japanese Copyright Act.
