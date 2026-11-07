#!/usr/bin/env python3
# Changelog: 2.28.6 — AIStudio_1085: dry-run preview crashed on a partial Namespace — line ~2471
#   read `args.api` directly while the `model` arg beside it was already `getattr`-guarded, so the
#   preview path (deliberately written to tolerate missing attrs) threw AttributeError under
#   test_dry_run_without_batch_previews_and_returns. Pre-existing (identical line in v2.28.4); NOT
#   caused by the _1071 write_markdown change — surfaced by EOS Step 1 (ais_test_ops). Guarded `api`
#   with the same default as argparse (http://localhost:8000). The real CLI always sets api, so this
#   only affects hand-built Namespaces (tests); the fix restores the path's original tolerate-partial intent.
# Changelog: 2.28.5 — AIStudio_1071: write_markdown now excludes ⚫ BLOCKED from the pass denominator
#   and the latency average, matching the console (AIStudio_1038). Before this, a constrained-tier
#   run where the fit guard refused every question wrote "Passed (binary): 0/10 (0%)" and
#   "Avg latency: 0.0s" into the report artifact — a machine (memory) event indistinguishable, on the
#   page, from a total quality collapse. The report now reads "— (0 of 10 scored; all BLOCKED)",
#   "🟢 0 · ⚫ 10", "n/a — no question ran"; and a partial block (1 ran, 9 blocked) reads "1/1 (100%)
#   · ⚫ 9" over the one real question's latency. Detection is shared with the console: rating ==
#   "BLOCKED". Fixes every constrained-tier report artifact; must precede the Suzanne 24 GB run so
#   that run produces auditable reports rather than ones needing re-annotation.
# Changelog: 2.28.4 — AIStudio_1062: CLI conformance + language pass on the batch path, from reading
#   a full 8-run log. (a) The batch preflight's ✅ had no ▶ announcing what produced it — CLI Output
#   §1 pairs every outcome with the action that caused it. (b) "Resident models cleared" printed when
#   nothing was cleared: a success message for work not done (Fit Checks Spec rule 2). It now reports
#   what it found. (c) The fit ⚠ answers a ▶ and so is a CHILD — indented per §1 (v1.6.0:
#   indentation marks parent/child). It also went to stderr, which un-indents it visually when
#   streams interleave; the batch-preflight path prints to stdout. (d) "canonical" is wrong under
#   --batch — these are THIS machine's runs, not the canonical pinned ones; the banner now names the
#   tier and the model, and carries temperature. (e) "wedges" was jargon, and the remedy did not say
#   where to run it. (f) The reclaim announced an intent and never reported the cost; it now states
#   the elapsed reload time. (g) Stray blank line before the batch summary.
# Changelog: 2.28.3 — AIStudio_1061: four batch defects, all found on the first real --batch run.
#   (a) EMULATION UNRECORDED. --batch spawns a subprocess per run; --emulate-ram was not passed, so
#       every child stamped itself m4max-128gb while running inside the parent's 24GB ballast. The
#       artifact denied the very condition it was measuring. Fixed by env (AIS_BENCH_EMULATED_GB),
#       NOT by argv: passing the flag would make the child lock a SECOND ballast on top of the
#       parent's. The child records; only the parent locks.
#   (b) FIT RESOLVED INSIDE THE LOOP. Each run's fit was checked just before it ran — against a
#       machine still holding the previous run's model. Run 2 was told 12b-it-qat "needs ~11GB but
#       only ~7GB is free" because 4b was still resident. Verbatim rule 3 of the Memory Fit Checks
#       Spec: check and act must not be separated by anything that changes what was checked. Now a
#       single BATCH PREFLIGHT clears residents once, resolves every run's model against that clean
#       baseline, and prints the resolved plan. A batch is unattended by definition — it must ask
#       everything it needs before it commits hours, or nothing at all.
#   (c) The per-run argv echo duplicated the descriptive line directly above it.
#   (d) A blank line sat inside the preflight bundle, against CLI Output §1.
# Changelog: 2.28.2 — AIStudio_1060: recalibrated the runtime estimate against measured data and
#   stopped implying a precision it cannot support. Three defects: (a) 2.5 s/GB under-predicted by
#   ~2x — gemma3:4b measured 22 s/question on a real 24GB Mac, the model said 10; (b) the range was
#   the point estimate x0.5-x2.0, so the LOWER bound was arithmetically unreachable; (c) latency was
#   modelled as linear in model size, which the data contradicts — 4b ran 22 s/q on a 24GB box while
#   12b ran 19 s/q on a 128GB one, so the MACHINE dominates and size barely predicts within it.
#   Now: floor 20 s/question, per-GB slope halved, asymmetric range (x0.8-x2.5) because runs
#   overrun far more often than they underrun, and the question count comes from the resolved runs
#   instead of assuming 10 each. Framed as "expect at least", not a bracket.
# Changelog: 2.28.1 — AIStudio_1059 follow-up: the two --dry-run previews still announced the old
#   "reload if free memory falls below 35%" while the decision itself had moved to the model's own
#   footprint in GB. A preview that describes behaviour the code no longer has is worse than no
#   preview — it is the silent-inconsistency antipattern (_1050) in its documentation form, and it
#   was caught by reading a dry-run rather than by any test. Both strings now read the same
#   _model_need_gb() the run will use, and say "unknown" honestly when the model is not yet named.
# Changelog: 2.28.0 — AIStudio_1059: memory is reported in GB, never percent, and the reload
#   threshold is the model's own footprint instead of a fixed 35%. Three defects closed at once:
#   (a) a percentage is unreadable under --emulate-ram, because it is a share of PHYSICAL RAM
#       while the run only sees the emulated amount — "10% free" meant 12.8GB of a 30GB machine;
#   (b) --mem-floor-pct's 35% default won a max() against the size-derived figure, so a backstop
#       intended for the unknown-size case OVERRODE the known one — calibrated for a 6GB model on
#       24GB, it fired on every question of a 12b run that answered fine at every reading;
#   (c) the reload was announced before the question that suffered it rather than after the one
#       that caused it, and claimed "later questions are unaffected" while firing 9 times.
#   Also records the machine in the report FILENAME (m4max-30gb-emu), so an emulated run can
#   never be mistaken for a native one.
# Changelog: 2.27.0 — AIStudio_1058: NEW --emulate-ram <GB>. Wires RAM (scripts/_mem_ballast.py,
#   libc mlock) so this machine behaves as if it had <GB>, making real memory scarcity reproducible
#   on a large box instead of only on the 24GB one. The unit is the machine being EMULATED, not the
#   amount wired. Named --emulate-ram, not --mem: --mem-track and --mem-floor-pct already exist and
#   mean different things; a third --mem* flag would be unreadable in a user command. Released via
#   atexit, so an aborted run never leaves memory wired. Also records `machine` in the report config
#   (chip + RAM + emulated target) — two runs on the same box at different ballast were previously
#   indistinguishable from their own artifacts.
# Changelog: 2.26.3 — every optional attribute in the dry-run preview is now read defensively in one
#   pass. Patching them one at a time as each AttributeError surfaced took three rounds; the block
#   should not assume ANY attribute a caller might omit.
# Changelog: 2.26.2 — _validate_args read the newer flags directly, so a caller constructing a
#   Namespace without them (tests, programmatic use) crashed before validation could run. Reads
#   every optional attribute defensively. The 2.26.1 fix patched the dry-run printer, which was not
#   where the AttributeError came from — the lesson being to read the traceback's frame rather than
#   the first plausible call site.
# Changelog: 2.26.1 — the single-run --dry-run block read args.mem_floor_pct / args.no_ollama_restart
#   directly, so any caller constructing a Namespace without the 2.24.0 flags crashed with
#   AttributeError (caught by test_dry_run_without_batch_returns_without_running). Reads defensively.
# Changelog: 2.26.0 — the residency exemption had been applied to the WRONG decision. Residency
#   means a model need not be REFUSED (it requires no room to load again); it must NOT mean the
#   model is exempt from being RECYCLED, because a resident model is the only kind that can have
#   accumulated per-question memory. Skipping the recycle for resident models disabled the whole
#   mitigation: observed live on 24GB, 7 of 8 questions blocked at a flat 27% while the model sat
#   loaded and the reclaim never fired. Also: no blank line before the run marker, and the per-run
#   'done →' line is dropped (the Reports section already states where output went).
# Changelog: 2.25.3 — ORDER FIX: the clean-baseline clear ran AFTER the memory-fit check. So bench
#   exempted an already-resident model ('already loaded — does not need room to load again'), then
#   immediately unloaded it, and the question was blocked for want of memory to load a model bench
#   had just evicted. Clearing now happens first, so the fit verdict describes the memory state the
#   run will actually have.
# Changelog: 2.25.2 — the clean-baseline step excluded the model being benchmarked, so it cleared
#   everything EXCEPT the one that mattered and then reported '✅ Already clean' while that model
#   held 8.6 GB. The exclusion was meant to avoid an unload/reload round-trip, but it made the
#   baseline meaningless — the run inherited memory from whatever ran before it. Now clears all
#   generative models; question 1 pays one model load, which a baseline should include.
# Changelog: 2.25.1 — the residency exemption now also applies at BATCH level. _resolve_fit_policy
#   still honoured a BLOCK for an already-loaded model, so whole runs were skipped ('needs ~11 GB
#   but only ~7 GB is free') while that model was resident and answering questions. Same premise
#   error as the per-question path, one level up.
# Changelog: 2.25.0 — AIStudio_1037, the decisive correction: an ALREADY-RESIDENT model is no longer
#   recycled or gated on load-time headroom. The fit guard answers 'is there room to LOAD this
#   model?' — but once it is loaded, free memory is low precisely BECAUSE the model occupies it, and
#   the model does not need that room a second time. Observed live on 24GB: the model answered a
#   question at 25% free and was then refused at 23%, and every alternate question was lost to a
#   reload it never needed. Residency is checked via `ollama ps` before any recycle decision.
# Changelog: 2.24.2 — three corrections to the 2.24.1 recycle, found by checking the logic against
#   the live 24GB log rather than re-reading the code. (1) the unload poll was capped at 10s, which
#   was a guess; an 8.8GB unload can take longer and giving up early costs a whole question, so it
#   is now 30s. (2) the trigger compared free memory to a FIXED 35%, but the real question is
#   whether THIS model still fits — too eager for a 4GB model, too late for an 11GB one; it now
#   derives the floor from the model's own footprint, with --mem-floor-pct as an absolute backstop.
#   (3) the message promised a pause of 'a few seconds' while the log directly above it showed a
#   75-second model load; it now says a full reload cost is paid.
# Changelog: 2.24.1 — AIStudio_1037: the mid-sweep reload now WAITS for the unload to land. `ollama
#   stop` returns when the request is accepted, not when memory is returned, so measuring
#   immediately reported the pre-unload figure — bench printed '✅ Reclaimed' with an unchanged
#   number and then blocked the very question the reload was performed for. Observed live on a 24GB
#   machine: memory rose +23 points DURING the blocked question. Now polls up to ~10s until free
#   memory rises above the floor, which makes the reclaim effective and turns a lost question into a
#   slow one. If memory does NOT recover, it says so instead of claiming success — the memory would
#   then not be held by the model process, and reloading it is aimed at the wrong target.
# Changelog: 2.24.0 — batch output is now navigable. (a) the Batch section opens with the whole arc
#   — how many runs, each id and description from the spec, and the total runtime estimate — before
#   any of it scrolls past; (b) each run announces itself with `▶ ▶ ▶ Run N of M: <id> — <desc>`, so
#   a multi-hour log can be scanned for where a run began; (c) per-run parameters stay in that run's
#   Input Parameters block; (d) Timeout joins them — it was only ever shown in the batch preview
#   line, so a single run never displayed the timeout it was actually using.
# Changelog: 2.23.2 — argparse's own failures (invalid --fit-policy choice, bad type, missing value)
#   bypassed our formatting entirely: argparse validates during parse_args(), calls error() and
#   exits first, so those arrived with no banner, no ❌ and a usage dump. error() is now overridden,
#   so every argument failure — ours and argparse's — has one presentation.
# Changelog: 2.23.1 — CLI Output conformance for the new validation: ❌ replaces the ad-hoc ✗ (the
#   STD has one error marker; two was drift, including in the pre-existing questions-stem error),
#   the banner now prints before a validation failure so it does not look like output from a
#   different program, sub-details indent 2 not 4, and argparse's prog is 'ais_bench' rather than
#   'bench.py' — users invoke the alias and have no reason to know the filename.
# Changelog: 2.23.0 — AIStudio_1050: argument validation at parse time. Previously accepted and
#   silently applied: --mem-floor-pct 150 (always true → reload before EVERY question),
#   --mem-floor-pct -10 (never true → silently disables the mitigation), --top-k 0/-5,
#   --temperature 5.0, --corpus '' (silently ran `demo` while printing a blank name), and
#   --canonical --model X (discarded the model, ran the pinned one — a user could believe they had
#   benchmarked a model they never ran). --canonical + --batch now also errors as conflicting verbs.
#   All fail at parse time with the reason and the fix, rather than downstream or not at all.
# Changelog: 2.22.1 — fix: the 2.22.0 canonical runtime estimate still did not print, because the
#   pinned model lives in the spec's top-level `model:` and each run dict usually omits it, so the
#   model list came out empty. Falls back to default_model, as the run-line printer already did.
# Changelog: 2.22.0 — three dry-run preview defects found by reading the output rather than checking
#   it ran. (1) --canonical printed NO runtime estimate, though 4 pinned large-model runs is the
#   longest thing the harness can launch; the estimate now covers the pinned path too. (2) the batch
#   preview never mentioned the clean-baseline policy or --mem-floor-pct, so the flag looked ignored;
#   it now states the policy as the single-run preview does. (3) the estimator bucketed models as
#   <9GB/>=9GB, giving a 10GB and a 21GB model identical estimates — it is now roughly linear in
#   model size (~2.5 s/GB, floor 8 s).
# Changelog: 2.21.3 — dry-run wording: the clean-baseline line now says what will actually happen
#   (clear first, reload mid-run if memory falls below the floor) rather than the terse 'reload below
#   N%', and the one-job line points at --help as well as the batch verbs.
# Changelog: 2.21.2 — dry-run cosmetics: colons aligned (the longest label, 'Clean baseline', set the
#   column width and the others were padded to it), and the section header is title case to match
#   Preflight / Input Parameters / Summary.
# Changelog: 2.21.1 — the single-run dry-run printed `Top K: None · Temperature: None`, because both
#   are resolved from corpus metadata at run time and are still None at preview. A preview that
#   misreports two of its four parameters is worse than none; it now names where each value will
#   come from.
# Changelog: 2.21.0 — (1) --dry-run now previews a SINGLE run as well as a batch. It previously
#   printed an advisory and exited, so `--dry-run` on a one-off job did nothing useful and could not
#   be used to check flags before committing to a sweep. (2) the clean-baseline step moved from the
#   Running section into Preflight, where it belongs — it is a check performed before the run, not
#   output of the run itself.
# Changelog: 2.20.3 — fix: the 2.19.1 empty-report-folder guard referenced `results` where the path
#   is resolved, which is BEFORE the run loop exists (ruff F821). The directory is now created at the
#   moment of writing instead, which achieves the same thing — a rejected run leaves no folder — and
#   cannot reference state that does not exist yet.
# Changelog: 2.20.2 — fix: the 2.20.0 flags were added with `parser.add_argument` but this module's
#   parser is named `p`, so bench.py raised NameError at import and would not run at all. Caught by
#   an end-to-end --dry-run smoke test rather than by ruff, which cannot know the intended binding.
# Changelog: 2.20.1 — (1) `--questions ''` now resolves to the corpus default set as documented;
#   argparse yields "" rather than None, so the `is not None` guard pushed an empty stem into
#   resolution and hard-failed on paths built from an empty string. (2) the unresolved-stem ✗ is red.
#   (3) the model picker prompts 'Your choice ❯' aligned with its instruction line.
# Changelog: 2.20.0 — AIStudio_1037 mitigation, both halves ON BY DEFAULT. (1) CLEAN BASELINE: stop
#   resident generative models before question 1 — a sweep that inherits a loaded model measures the
#   previous run's leftovers, and on 24GB that alone decided whether the last three questions ran.
#   (2) MID-SWEEP RECYCLE: when free memory falls below --mem-floor-pct (default 35), reload the
#   model to reclaim accumulated working memory, announcing the pause so it does not read as a hang.
#   Neither addresses the root cause — the 2026-07-18 constrained run showed the per-question cost is
#   NOT proportional to retrieved-context size — but together they turn 'the tail of the sweep is
#   refused' into 'the sweep takes ~10s longer'. Opt out with --no-ollama-restart.
# Changelog: 2.19.3 — the interactive prompts now flush. stderr is unbuffered at a terminal but
#   BLOCK-buffered once redirected or piped, so `ais_bench ... 2>&1 | head` swallowed the `\u276f`
#   prompt and the run looked hung while it was actually waiting for input.
# Changelog: 2.19.2 — presentation fixes from the first live constrained run: (1) the BLOCKED glyph
#   was ⚫, which is black-on-black and effectively invisible in a dark terminal — now 🔲 (dark fill,
#   light border) so it reads on both themes; (2) the blocked-remedy line now leads with an indented
#   ❌ rather than a neutral ·, since it is a failure the user must act on, not a footnote.
# Changelog: 2.19.1 — the report directory is created only when there are results to write. A run
#   against a non-existent corpus used to leave a real benchmarks/<corpus>/reports/ tree behind
#   before being rejected — an empty folder that reads as evidence a corpus was benchmarked.
# Changelog: 2.19.0 — AIStudio_1014 + _1041. (1) GROUNDEDNESS: now that _1039 captures the retrieved
#   chunks, a zero-citation RED is checked against them. High lexical overlap (>=70%) re-rates to
#   AMBER 'uncited but grounded' — an attribution failure, not a content one; low overlap (<40%) is
#   flagged as possible fabrication. Proven necessary by `digital_banking_strategy`, scored RED on
#   two Beast runs while every distinctive phrase in its answer appeared verbatim in the context.
#   Crude by design (lexical, not entailment): it cannot prove faithfulness, but it separates
#   'built from the context' from 'built from nowhere', which is the distinction that changes the
#   rating. (2) _1041: after a --fit-policy force, warn that a wedged model stays resident and give
#   the `ollama stop` line — otherwise the NEXT run silently sees a starved machine.
# Changelog: 2.18.1 — AIStudio_1039: the JSON report now carries the retrieved context per question
#   (api.py >=1.18.0 returns it by default), so faithfulness can be audited offline.
# Changelog: 2.18.0 — AIStudio_1038: a fit-guard BLOCK is now its own rating (⚫ BLOCKED), not 🔴.
#   Detection needs BOTH the advisory phrasing AND sub-1s latency, so a fast real answer is never
#   misclassified. Blocked questions are excluded from the pass-rate denominator AND from the
#   latency average (a 0.02s non-run used to drag it — 'avg 6.6s' on a run whose only real question
#   took 66s), and the summary names them explicitly with the remedy. Rationale: the machine
#   declining to run a question is a memory event, not a quality defect; conflating them made
#   constrained-box pass rates uninterpretable.
# Changelog: 2.17.0 — review pass: (1) the corpus-failure usage line now points at `ais_bench --help`;
#   (2) 'passed (binary)' → 'passed (binary test)'; (3) Query-expansion renders on/off, not 1/0;
#   (4) NEW --mem-track / --no-mem-track (default ON while _1037 is open) gates the PER-QUESTION
#   memory column only — the run-tail recap and the JSON record are unconditional, because a memory
#   warning must never hide behind a flag nobody passed; (5) the recap now reports the LOWEST point
#   seen during the run, not just the end value — a transient dip is what trips the guard mid-sweep
#   and it can recover before the run ends.
# Changelog: 2.16.4 — removed an orphaned blank-line print before the fit check: it dated from when
#   the fit gate opened its OWN --- Preflight bundle, and after the sections were unified it left a
#   gap in the middle of the checks.
# Changelog: 2.16.3 — Preflight's informational lines moved from stderr to stdout. Mixing streams
#   inside one section interleaved unpredictably (a phantom blank line after the corpus check) and
#   non-error output does not belong on stderr. Errors still go to stderr.
# Changelog: 2.16.2 — batch output polish: `--- Batch` section header re-homed here (it was the
#   wrapper's until v1.10.1); the run-count line uses `•` (section-level) with no leading blank;
#   the runtime estimate now prints INSIDE --dry-run, which is when the hours are being decided.
# Changelog: 2.16.1 — ruff SIM102: flatten the nested preflight guard into one condition.
# Changelog: 2.16.0 — AIStudio_1040: --batch is now machine-adaptive and --canonical is the exact
#   reproduction verb (they were the same flag; --canonical was a deprecated alias).
#     --canonical            reproduce the audited runs with their PINNED models (comparability)
#     --batch                every set twice: smallest INSTALLED + largest that FITS (the 4x2)
#     --batch --model X      X for every set (per-run fit gate still applies)
#     --batch --model largest|smallest   explicit tier selection
#   Rationale: a 24GB box could not run the reference suite AT ALL (pinned 27b wedges), while the
#   pinned spec is exactly what makes published numbers comparable — so the two needs got two verbs.
#   Adds an order-of-magnitude runtime estimate before execution (bare --batch is 8 runs = hours)
#   and reports the resolved model set; --dry-run shows the expanded run list.
# Changelog: 2.15.0 — (1) BUG: Preflight lived inside _resolve_fit_policy(), which only runs when
#   --model is passed — so `ais_bench --corpus nonexistent` ran EIGHT default questions against a
#   corpus that does not exist instead of aborting. Preflight now opens in main() right after the
#   banner, unconditionally. (2) The 'no questions file — using defaults' line is now a `·`
#   sub-detail under ▶ Checking questions..., not a stray pre-section print. (3) Bullet split per
#   CLI-Output review: `•` = section-level supplementary info, `·` = indented sub-detail.
# Changelog: 2.14.1 — (1) reverted the blank line before each section separator (reviewed live:
#   denser reads better). (2) The corpus/questions preflight MOVED here from ais_bench.sh: the
#   wrapper aborted before python ran, so a bad --corpus printed ❌ with NO identity banner,
#   violating CLI-Output STD §2 ('very first line, unconditionally'). bench.py now owns banner +
#   every check, and failures render as ❌ + guidance inside --- Preflight. (3) pandoc note back
#   to ⚠ per Manuel (the real fix is install-side: weasyprint is pip-installable, pandoc is brew).
# Changelog: 2.14.0 — CLI-Output conformance pass (Manuel review 2026-07-18): (a)(d) `_sep()` now
#   emits a blank line before every section separator except the first, so the banner and each
#   block get air; (b) write_markdown no longer prints the .md filename mid-Summary (it was
#   duplicating the --- Reports listing); (e) NEW `--- Reports` section with an `✅` parent line;
#   (c) the pandoc nag is no longer a per-run `⚠` — a missing optional PDF toolchain is not a
#   warning, and months of crying wolf trains the eye to skip real ones. It is now a neutral `·`
#   sub-detail inside --- Reports.
# Changelog: 2.13.1 — AIStudio_1037: the drift footer no longer counts the one-time MODEL LOAD as
#   accumulation. Q1's before-sample precedes residency, so an 8B on 128GB showed a fixed ~-5 that
#   looked like a leak. Now reports `load -5 · steady 91% → 91% at end (+0 over N questions after
#   load)` and only warns on a post-load slide (>=2 measured questions, <=-10 points).
# Changelog: 2.13.0 — AIStudio_1037 INSTRUMENTATION: per-question free-memory sampling.
#   Each question now prints `mem <before>%→<after>%` and the run tail prints the total drift
#   (`52% at start → 23% at end (-29 points)`) with a warning when the slide is large or the
#   run ends low on headroom. Both values persist to the JSON (`memory.free_pct_before/after`).
#   Reads macOS `memory_pressure` — the same source api._available_memory_bytes uses, so the
#   printed number is what the fit guard decides on. Diagnostic only: no behaviour change, and
#   it degrades silently (None) off-macOS. Purpose: distinguish a genuine content miss from a
#   fit-guard BLOCK caused by the sweep starving itself, and to choose between the candidate
#   fixes (release per-question KV vs clean baseline at launch) from data rather than guesswork.
# Changelog: 2.12.4 — fixed double period ("hang..", "right now..") — _fit_warn/_fit_err already
#   append the period; callers no longer pass their own. (Text-only.)
# Changelog: 2.12.3 — Fit gate rebuilt as a count-based picker (Manuel, 2026-07-17), conforming to
#   CLI Output STD §10.3-D. When the chosen model is BLOCKed and --fit-policy is absent, the gate now
#   branches on how many OTHER models fit: 0 → dead-end (free memory / Tutorial §2.5 / restart);
#   1 → lettered inline "(r)un <model>, (f)ree memory & restart, (Enter) cancel"; ≥2 → uniform numbered
#   list (models largest-fitting-first with "run on this", then Free-memory-&-restart, then Cancel;
#   Enter = Cancel). New _fetch_fitting_models() returns the FIT/WARN generative set from /models. The
#   old (r)etry-that-re-polls-in-process is GONE — "free memory" now directs to ais_restart (state
#   change realized by restart, not a live poll). All non-run exits end "❌ Stopped — no benchmark run."
# Changelog: 2.12.2 — CLI Output STD §10 conformance: options comma-separated (not 3-space), cursor is
#   ❯ (U+276F) inline, unrecognized input reprompts once ("· didn't catch that") then falls to the Enter
#   default. No logic change.
# Changelog: 2.12.1 — Fit-gate polish (Manuel, 2026-07-16): (a) fixed double-period ("hang..") by
#   stripping the trailing "." from the server reason before formatting; (b) retry no longer restates
#   the full warning — it prints one concise "still doesn't fit — <reason>" line; (c) NO-MODEL-FITS
#   dead-end: when nothing generative fits (rec is None), the gate says "No model fits this machine
#   right now / free memory or see Tutorial §2.5 / then restart: ais_start" instead of offering a
#   downgrade that doesn't exist. No logic change to the fit decision.
# Changelog: 2.12.0 — Interactive fit gate reworked (Manuel, 2026-07-16): when --fit-policy is absent
#   and a run is BLOCKed, bench no longer offers a [YES/n] "proceed anyway" — it never silently runs
#   the too-big model. Instead: `(r)etry after closing other apps` (re-reads free memory and
#   re-evaluates — the run proceeds if it now fits), `(d)owngrade to <rec>` (run the fitting model),
#   or Enter/anything-else → stop (fail-closed). Retry loops until fit, downgrade, or stop. This makes
#   the memory-headroom path actionable (close apps → retry) rather than binary. --help updated.
# Changelog: 2.11.1 — CLI Output STD §2 conformance for the fit gate: _resolve_fit_policy now emits a
#   `--- Preflight` section label + a `▶ Checking model fit...` action line, with the verdict/skip as
#   `⚠`/`ℹ` detail lines under it (was two bare `⚠` lines with no section header). Single-run site drops
#   its redundant post-skip warning (the resolver already prints the reason). No fit-logic change.
# Changelog: 2.11.0 — AIStudio_1012: --dry-run. With --batch, prints the resolved run set (id · corpus
#   · model · scope · questions · top_k · timeout) from bench_canonical.yaml and EXITS without running
#   the multi-hour suite. Guarded: --dry-run WITHOUT --batch stops with a notice rather than silently
#   executing a single run (anti-silent-failure). Preview → stdout; the notice → stderr.
# Changelog: 2.10.0 — AIStudio_1020: --fit-policy {skip,downshift,force}. Before a run dispatches a
#   model, bench asks the API's /models `fit` field (the ONE guard policy in app/model_fit.py — no
#   divergent bench-side arithmetic) whether it fits this box. On a BLOCK (e.g. 27b on 24GB, which
#   loads then hangs): skip → don't run, log a loud partial SKIP (never a silent gap in the summary);
#   downshift → auto-switch to the recommended fitting model, annotated; force → run anyway with a
#   warning. If --fit-policy is ABSENT and a run is BLOCKed, bench STOPS and confirms [YES/n] before
#   continuing (per Manuel) — TTY-gated on stdin: with no terminal to answer (fully non-interactive)
#   it FAILS CLOSED (❌, exit 1) rather than guess. FIT/WARN/unknown and unspecified --model run as
#   before. Conforms to STD - AIStudio - CLI Output (⚠/❌/·/ℹ symbols, prompt+warnings to stderr so a
#   tee'd report stays clean). NOTE: the [YES/n] gate has no CLI-Output-STD precedent — flagged.
# Changelog: 2.9.5 — A19-adjacent: PDF generation weasyprint step made reliable. The html→pdf
#   render previously wrote a temp .py and ran it via subprocess under sys.executable — if that
#   interpreter differed from the one running bench.py (common: bench under venv, sys.executable
#   pointing elsewhere), the weasyprint import failed and printed "install weasyprint" even when
#   it WAS installed. Now imports weasyprint in-process (same env as bench.py), so a present
#   weasyprint is always found; ImportError → the honest install hint, other errors → a distinct
#   weasyprint-error message (no longer mislabeled as not-installed). pandoc step (md→html)
#   unchanged; its FileNotFoundError → brew install pandoc hint unchanged. temp-file cleanup now
#   in a finally so it runs on both success and failure.
# Changelog: 2.9.4 — A18 (operator-workflow leaks in civilian output). (1) Report footer printed
#   "Upload zip and say 'audit that report' for qualitative review" — a Claude-session
#   instruction meaningless to a public user; replaced with a real hint (open the .md report).
#   (2) --scope --help string named _scope_common_ops (a gitignored operator file); dropped the
#   operator-file name, kept the resolved-path explanation. Same reverse-leak class as A1/A2.
# Changelog: 2.9.3 — A2 fix: `--batch-id <ID>` alone now triggers batch mode. --batch-id sets
#   dest `canonical_id`, but the dispatch gate only checked `canonical` (set by --batch) — so
#   `ais_bench --batch-id D` (no --batch) silently fell through to a single run on the DEFAULT
#   corpus (demo) instead of running canonical run D. Now the gate fires on either flag.
# Changelog: 2.8.4 — Batch mode: child runs spawned by run_canonical now suppress their own
#   [ais_bench v… ] header (env AIS_BENCH_CHILD=1 on the child; main() skips the header when set).
#   The parent prints one header + the ▶ banner IDs each run — kills the N+1 header repetition in
#   --batch output. Added module-level `import os` (was only a local import in the PDF block).
# Changelog: 2.8.3 — VERSION constant synced 2.7.3 → 2.8.3 (was lagging the 2.8.2 changelog
#   head — the T2.52 trap: bump the field the tool reads, not just the comment). CLI Output STD:
#   batch banner de-bolded to a `·` info line (was a competing [ ] header); per-run ──► → ▶
#   (──► not in the §1 symbol table). Docstring: stale --subset → --scope (removed 2.8.0).
# Changelog: 2.8.2 — Flag rename: --batch is now the primary flag for the pinned run set
#            (--canonical kept as a silent deprecated alias; same dest, so behavior identical).
#            --batch-id mirrors --canonical-id. NOTE: ais_bench.sh wrapper still keys its
#            preflight-skip on --canonical — wrapper update to also skip on --batch is OWED.
# Changelog: 2.8.1 — Canonical/batch spec relocated: --canonical now reads
#            benchmarks/batch/bench_canonical.yaml (was flat benchmarks/bench_canonical.yaml);
#            legacy flat path kept as fallback. Help strings updated.
# Changelog: 2.8.0 — Questions resolver: named subsets now live in benchmarks/<corpus>/questions/
#            (mirrors data/corpora/<corpus>/scopes/). load_questions tries questions/ first, flat
#            <corpus>/ kept for back-compat. A NAMED --questions stem that does not resolve is now a
#            HARD ERROR (SystemExit) — never silent-falls-back to defaults (silent-failure HALT rule).
#            Empty --questions still resolves the corpus default superset benchmarks/<corpus>/<corpus>_
#            questions.yaml. Stale June_2026 help-ref updated to questions/sec_10k_frontier_questions.yaml.
# Changelog: 2.7.0 — report now records the actual run manifest: scope name + resolved firm
#            universe, and the questions file path + content SHA-8 (pins the exact question
#            set, label-drift-proof). Written to BOTH the JSON config block (recorded) and the
#            MD Configuration section (shown). Closes the "report must show the scope manifest" TODO.
# Changelog: 2.6.0 — add --timeout flag (default 120s); threaded through run_query to the
#            per-question urlopen. Slow large models (gemma3:27b) need --timeout 300 on heavy
#            multi-firm questions that otherwise hit the 120s wall with 0 citations.
# Changelog: 2.4.0 — Unified-scope wiring (step 3). --scope now LOADS + validates a scope
#              via scripts/_scope_common_ops (hard-error on a missing named scope, AIStudio_882)
#              and exposes its firm-token universe (retrieval restriction is the paired step,
#              pending the --scope ↔ /ask source_path mechanism). --scope no longer resolves
#              question filenames. --lang → --lang_questions (filters question_language, not the
#              firm filing-language; the EN/non-EN firm split is --scope's job now). Added
#              --keywords {on,off} (keyword-channel ablation; off = old no_keyword_hint). Removed
#              --subset + the hardcoded FIRM_SUBSETS registry (firm grouping is a scope file now).
# Changelog: 2.0.12 — Remove --difficulty flag (redundant — difficulty is encoded
#              in questions filename; --questions basic implies difficulty:basic).
#              Add --scope flag. Fix stem resolution to try corpus_scope_stem,
#              corpus_stem, stem_questions patterns before falling back to stem.yaml.
# Changelog: 2.0.11 — Fix stem expansion: try {corpus}_{stem}_questions.yaml and
#              {stem}_questions.yaml before {stem}.yaml. Enables --questions basic
#              to resolve esef_banks_basic_questions.yaml. Also adds scope-aware
#              resolution: {corpus}_{scope}_{stem}_questions.yaml when --scope active.
# Changelog: 2.0.10 — AIStudio_840 addendum: entity_count field added to
#              load_questions() (v1.2 schema). Captures number of distinct entities
#              needed to answer — analytical field complementing entity_filter.
# Changelog: 2.0.9 — AIStudio_840: questions schema v1.2 support. load_questions() now reads question_language, answer_location, section_count, data_type, difficulty fields (all optional, backward compatible). filter_questions() gains difficulty= parameter. --difficulty flag added (basic|standard|complex). Per-question verbose output shows difficulty + answer_location.
# Changelog: 2.0.8 — AIStudio_841: implement --verbose (-v) and --super-verbose (-vv).
#             --verbose: chunks_retrieved, entity_filter, first_source per question.
#             --super-verbose: retrieval_query, entity_tokens, keywords, model_used, answer preview.
#             Requires api.py v1.8.8 (chunks_retrieved in AskResponse).
# Changelog: 2.0.7 — AIStudio_841 TODO: --verbose (chunks_retrieved, effective_k, entity_filter,
#             first source per question) and --super-verbose (retrieval_query, entity tokens,
#             keywords, model_used, full answer, all citations). Requires AskResponse to return
#             chunks_retrieved + effective_k. Filed HIGH/WEEK.
# Changelog: 2.0.6 — MD report shows retrieval_query (post-expansion), model_used,
#             entity_filter, keywords per question. Replaces firm/year placebo fields.
# Changelog: 2.0.5 — AIStudio_840: wire keywords from YAML through run_query() to
#             /ask payload. Previously keywords were evaluation-only (used by evaluate()
#             for mechanical scoring) but never sent to the API for BM25 boosting.
#             All 17 previous runs had keywords=None reaching retrieve().
# Changelog: 2.0.4 — fix evaluate() failure return missing citation_count and other keys;
#             bench.py crashed with KeyError when API request failed mid-run.
# Changelog: 2.0.3 — move bold bracketed header to Python per STD §7. Shell wrapper
#             no longer prints version header. bench.py main() prints it as first line.
# Changelog: 2.0.2 — AIStudio_829: benchmark reports bundled as zip (json+md+pdf).
#             Audit trigger: "audit that report" — Claude reads zip, adds qualitative
#             ratings + comments, produces _audited_ zip. Protocol in THINK Master T2.47.
# Changelog: 2.0.1 — AIStudio_828: accent + hyphen normalization in evaluate().
#             flag if < 0.1 on non-trivial questions. Language marker (*) for non-English
#             questions via YAML language field. Remove "all keywords found" from terminal
#             output — keyword pass is the pass condition, not a separate signal.
#             Base Top K label in Configuration section (effective K per AIStudio_825).
# Changelog: 1.9.9 — fix keywords field: read "keywords" first, fall back to "expected_keywords";
#             add Alpha and Min Score to report Configuration markdown section.
# Changelog: 1.9.8 — CRITICAL: entity_filter field was not extracted from YAML
#             questions during load_questions() — q.get("entity_filter") always
#             returned None. Added entity_filter to the question dict.
# Changelog: 1.9.7 — auto-copy .md report to ~/Downloads/ at end of run
#             so the operator tooling picks it up immediately.
# Changelog: 1.9.6 — fix evaluate() over-aggressive no_info_signal:
#             only penalize no_info when citation_count == 0. When model has
#             citations it is answering substantively — hedging about missing
#             firms is honest, not a failure.
# Changelog: 1.9.5 — corpus metadata defaults applied for top_k/temperature/alpha/min_score
#             when not explicitly passed via CLI. Uses None sentinel.
# Changelog: 1.9.4 — --questions accepts stem (no path, no .yaml extension);
#             auto-expands to benchmarks/<corpus>/<stem>.yaml.
#             Example: --questions sec_10k_questions_no_filter
# Changelog: 1.9.3 — Fix evaluate() false positives/negatives:
#             (a) 0 citations always fails regardless of keyword pass
#             (b) keyword check restricted to substantive answer only —
#             keywords found in refusal phrases no longer count as keyword pass
#             (c) no_info_signal phrases expanded with observed patterns
# Changelog: 1.8.1 — AIStudio_752: add --alpha flag for hybrid retrieval; pass hybrid_alpha
#            to /ask payload. Removes env var workaround.
"""
AIStudio RAG Benchmark Script
Usage:
    ais_bench                                            # demo corpus, defaults
    ais_bench --corpus sec_10k --top-k 10               # SEC corpus
    ais_bench --corpus demo --model llama3.1:70b        # 70b model

Question scope filtering (sec_10k):
    ais_bench --corpus sec_10k --topics "AI Risk Evolution"
    ais_bench --corpus sec_10k --scope big_banks
    ais_bench --corpus sec_10k --question-ids capital_ratios_trend,latency_test
    ais_bench --corpus sec_10k --topics "Capital & Financial Position" --scope big_banks

Flags:
    --corpus        Corpus name to query (default: demo)
    --top-k         Number of chunks to retrieve (default: 5)
    --temperature   LLM temperature (default: 0.3)
    --model         Model to use (default: from API config)
    --questions     Path to YAML question file (auto-detected from corpus name if omitted)
    --api           API base URL (default: http://localhost:8000)
    --timeout       Per-question HTTP timeout in seconds (default: 120; raise for slow large models)
    --no-markdown   Skip writing .md report
    --full          Include full answers in report (default: first 4 paragraphs)
    --firm          Inject firm filter into all queries (overrides YAML firm fields)
    --scope         Restrict the retrieval firm-universe to a named scope file:
                    benchmarks resolve <corpus>_<scope>_scope.yaml (e.g. big_banks, bulge_bracket,
                    asset_managers, exchanges, insurance, custody, boutiques). Missing scope = hard error.
    --topics        Filter questions by topic name (comma-separated, AND with --scope)
    --question-ids  Filter to specific question IDs (comma-separated, AND with other filters)
    --alpha         Hybrid retrieval alpha: 0.0=pure vector, 1.0=pure BM25, None=backend default

Output files (in benchmarks/<corpus>/reports/):
    benchmark_<corpus>_<model>_<descriptors>_<YYYY-MM-DD_HHMM>.json
    benchmark_<corpus>_<model>_<descriptors>_<YYYY-MM-DD_HHMM>.md
    benchmark_<corpus>_<model>_<descriptors>_<YYYY-MM-DD_HHMM>.pdf  (if pandoc + weasyprint installed)
    (descriptors: scope/questions/top_k/etc.; datetime is always the last field — Naming STD §2)

Question file auto-detection (in order):
    benchmarks/<corpus>/<corpus>_questions.yaml
    data/corpora/<corpus>/<corpus>_questions.yaml
    Built-in defaults (SEC 10-K questions — fallback only)
"""

from __future__ import annotations

import argparse
import atexit as _atexit
import hashlib
import json
import os
import re
import subprocess
import time

try:
    import yaml as _yaml

    _YAML_AVAILABLE = True
except ImportError:
    _YAML_AVAILABLE = False
import sys
from datetime import datetime
from pathlib import Path

# Shared scope resolver (scripts/_scope_common_ops.py). bench lives in benchmarks/,
# the resolver in ../scripts/ — prepend it to the path before import. Single source of
# truth for scope load/validate + entity selection (AIStudio_882 hard-error contract).
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import _mem_ballast  # noqa: E402
import _scope_common as _scope  # noqa: E402

# Version — single source of truth for the operator tooling and runtime display.
# Must be within first 8KB (extract_version limit). No # Version: comment.
# Changelog: 2.7.3 — Naming STD §2 conformance: timestamp moved to the END of base_name,
#            after all descriptors (was mid-string). New: benchmark_{corpus}_{model}{suffix}_{ts}.
#            Legacy reports keep their old mid-string order on disk; new reports are datetime-last.
# Changelog: 2.7.2 — Naming STD §2 descriptor ordering: filter_suffix fields now ordered
#            LEAST-VOLATILE-FIRST (questions → scope → sub-selectors → ablations → top_k),
#            and a `questions` stem descriptor was added (non-default sets self-label; the
#            default set stays unlabelled). Run B (June_2026) no longer collides with run A.
# Changelog: 2.7.1 — AIStudio_931 correction (Naming STD §14 / Command Dev §3a). --canonical is now
#            pure orchestration: sub-runs write standard benchmark_{corpus}_{model}_{timestamp}{suffix}
#            reports into benchmarks/<corpus>/reports/ — no copy, no rename, no sample_reports/ dir
#            (removed the fragile newest-by-mtime heuristic, the AIStudio_930 clock trap). Added a
#            top_k{N} descriptor to filter_suffix so runs differing only by K are distinguishable.
# Changelog: 2.7.0 — AIStudio_931 (provisional #): --canonical mode. Runs the pinned set from
#            benchmarks/bench_canonical.yaml (the four TUTORIAL §5.9 runs) via the normal
#            single-run path. +--canonical-id to run one. Inert (graceful exit) when the spec yaml
#            is absent — ships safe before the apparatus is finalized.
# Changelog: 2.5.0 — AIStudio_882 (scope application): --scope now RESTRICTS retrieval.
#            scope_tokens ride the /ask allowed_source_paths field (server ANDs them with
#            each question's entity logic — intersect). Closes the 2.4.0 deferred seam.
# Changelog: 2.4.0 — Unified-scope wiring (step 3): --scope loads+validates via
#            _scope_common_ops (hard-error 882) and exposes the firm-token universe;
#            --lang→--lang_questions (question_language, not firm filing-language);
#            +--keywords {on,off} (keyword ablation); −--subset/FIRM_SUBSETS.
# Changelog: 2.3.0 — AIStudio_878: amber rating. evaluate() returns rating ∈ {GREEN,AMBER,RED}
#            + weighted score, demoting keyword_pass from the binary verdict to a soft signal.
#            RED = no citations / honest-empty / wrong firm (entity_coverage==0 with filter active);
#            GREEN = cited + right-firm + honest + keywords ok + adequate density;
#            AMBER = cited + plausibly right but a soft weakness (keyword miss, low density,
#            partial coverage) → audit. Binary "pass" retained for back-compat. Console + summary
#            + report surface the tri-state. Thresholds are v1 defaults — calibrate vs audited runs.
# Changelog: 2.2.1 — AIStudio_875 lint fixes: F821 _eff_kw→_q_kw straggler (super-verbose path),
#            SIM108 ternary for _eff_ef.
# Changelog: 2.2.0 — AIStudio_875: REPLACE --augment-from with --query-expansion N (default 1) +
#            --entity-filter {none,yaml,auto} (default auto). Two orthogonal axes the conflated
#            --augment-from could not express (F8 finding). Maps: scaffold≡--query-expansion 1 --entity-filter yaml;
#            auto≡--query-expansion 1 --entity-filter auto; none≡--query-expansion 0 --entity-filter none.
#            Server (api.py v1.9.0) does the auto entity→source_path filter wiring.
# Changelog: 2.1.0 — AIStudio_867: add --augment-from {scaffold,ui,auto,none} (default ui).
#            Controls which hint source bench forwards to retrieval, isolating the
#            scaffold-vs-auto frontier. DEFAULT CHANGE: un-flagged ais_bench now forwards
#            UI keywords only (no hand-fed entity_filter) — was implicit scaffold. Pass
#            --augment-from scaffold for the prior entity-isolation behavior. 'auto' forwards
#            no hints and forces hybrid so server query-analysis (GLEIF/glossary) expansion
#            fires. Verbose/config output reflects EFFECTIVE sent hints, not YAML values.
# Changelog: 2.9.2 — AIStudio_941: batch runner reads a top-level `timeout:` in bench_canonical.yaml
#            (mirrors top-level `model:`). Resolution per-run spec timeout → top-level spec timeout →
#            parent --timeout → 120. A canonical run now carries its own timeout; no --timeout 300 needed.
# Changelog: 2.9.1 — AIStudio_941: evaluate() failed-request branch now returns rating="RED" + the
#            5 keys it previously omitted (score/keyword_pass/entity_coverage/entities_missing/rating),
#            so timed-out questions score as RED instead of blank-undercounting, and the report renderer
#            can't KeyError on a failed row (the mid-run crash noted in the 2.x history).
# Changelog: 2.9.0 — AIStudio_940: --batch/--canonical now propagates --timeout to sub-runs (per-run
#            spec `timeout` wins, else inherit the parent's --timeout). Fixes `ais_bench --canonical
#            --timeout 300` silently not reaching children — heavy questions on the larger _958 window
#            could hit the 120s wall → HTTP fail → mechanical RED.
VERSION = "2.28.6"
SCRIPT_LABEL = f"ais_bench v{VERSION} — AIStudio RAG Benchmark"

# ── CLI ───────────────────────────────────────────────────────────────────────


def _sep(label: str) -> None:
    """Print a dim italic section separator per STD - AIStudio - CLI Output."""
    print(f"\033[2m\033[3m--- {label}\033[0m")


def parse_args() -> argparse.Namespace:
    class _Parser(argparse.ArgumentParser):
        """ArgumentParser whose errors match the rest of this tool's output.

        argparse validates `choices=`, types and required args itself, calls error() and exits before
        any of our code runs — so those failures arrived with no banner, no ❌, and a three-line usage
        dump the user has to scan for the actual problem. Same failure, two presentations. Overriding
        error() puts every argument failure through one format.
        """

        def error(self, message: str):  # noqa: D102
            print(f"\033[1m[{SCRIPT_LABEL}]\033[0m", file=sys.stderr)
            print("❌ Invalid arguments — nothing was run.", file=sys.stderr)
            print(f"  · {message}", file=sys.stderr)
            print("  · Run `ais_bench --help` for the full list of options.", file=sys.stderr)
            raise SystemExit(2)

    p = _Parser(prog="ais_bench", description="AIStudio RAG Benchmark")
    p.add_argument("--corpus", default="demo", help="Corpus name")
    p.add_argument(
        "--scope",
        default=None,
        help=(
            "Scope stem naming a firm subset, resolved to "
            "data/corpora/<corpus>/scopes/<corpus>_<scope>_scope.yaml (e.g. "
            "--scope esef_banks_lang_noen, or the bare stem 'lang_noen'). LOADED + "
            "validated at startup — a missing named scope is a hard error (AIStudio_882), "
            "never a silent fallback. Restricts the retrieval firm-universe to the scope's "
            "firms; does NOT filter questions (use --questions / --question-ids / "
            "--lang-questions for that)."
        ),
    )
    p.add_argument("--top-k", type=int, default=None, help="Top K chunks to retrieve (default: corpus metadata or 5)")
    p.add_argument("--temperature", type=float, default=None, help="LLM temperature (default: corpus metadata or 0.3)")
    p.add_argument("--model", default=None, help="Model ID (default: API default)")
    p.add_argument("--questions", default=None,
                    help="Path to questions YAML file, or bare stem (e.g. sec_10k_questions_no_filter). "
                         "Stem auto-expands to benchmarks/<corpus>/<stem>.yaml.")
    p.add_argument("--api", default="http://localhost:8000", help="API base URL")
    p.add_argument("--timeout", type=int, default=120,
                   help="Per-question HTTP timeout in seconds (default: 120; raise for slow large models, e.g. gemma3:27b)")
    p.add_argument("--no-markdown", action="store_true", help="Skip writing .md report")
    p.add_argument("--full", action="store_true", help="Include full answers in report")
    p.add_argument(
        "--firm",
        default=None,
        help=(
            "Firm name to inject into all queries (e.g. 'Wells Fargo'). "
            "Overrides any per-question 'firm' field in the YAML. Caller is "
            "responsible for spelling and firm selection."
        ),
    )
    p.add_argument(
        "--topics",
        default=None,
        help=(
            "Filter questions by topic name (comma-separated). "
            "Example: --topics 'AI Risk Evolution,Capital & Financial Position'"
        ),
    )
    p.add_argument(
        "--question-ids",
        default=None,
        help=(
            "Filter to specific question IDs (comma-separated). "
            "Example: --question-ids capital_ratios_trend,latency_test"
        ),
    )

    p.add_argument(
        "--alpha",
        type=float,
        default=None,
        help="Hybrid retrieval alpha: 0.0=pure vector, 1.0=pure BM25. None=corpus metadata or backend default.",
    )
    p.add_argument(
        "--min-score",
        type=float,
        default=None,
        dest="min_score",
        help="Minimum chunk score threshold. None=corpus metadata or backend default.",
    )
    p.add_argument(
        "--lang-questions",
        dest="lang_questions",
        nargs="+",
        default=None,
        metavar="LANG",
        help=(
            "Filter questions by the language the QUESTION is phrased in "
            "(question_language field; space-separated). Example: --lang-questions en. "
            "NOTE: this is NOT the firm filing-language — the EN/non-EN firm split is now "
            "done with --scope (e.g. --scope esef_banks_lang_noen). Questions without a "
            "question_language field default to 'en'."
        ),
    )
    p.add_argument(
        "--keywords",
        choices=["on", "off"],
        default="on",
        help=(
            "Keyword (BM25) channel toggle. 'on' (default) forwards each question's keywords "
            "to retrieval; 'off' suppresses them — the keyword-channel ablation (the old "
            "no_keyword_hint variant). Independent of --entity-filter (the entity ablation). "
            "no_scaffold ≡ --entity-filter none --keywords off."
        ),
    )
    p.add_argument(
        "--verbose", "-v",
        action="store_true",
        help=(
            "Per-question: show chunks_retrieved, effective entity_filter, first source. "
            "AIStudio_841."
        ),
    )
    p.add_argument(
        "--super-verbose", "-vv",
        action="store_true",
        dest="super_verbose",
        help=(
            "Per-question: show retrieval_query (post-expansion), entity tokens, "
            "keywords sent, model_used, and full answer text. Implies --verbose. "
            "AIStudio_841."
        ),
    )

    p.add_argument(
        "--query-expansion",
        dest="query_expansion",
        type=int,
        default=1,
        metavar="N",
        help=(
            "Entity-name expansion repeat count (AIStudio_875). 0 = off (raw query); "
            "1 = each recognized entity's canonical name appended once (DEFAULT); "
            "N>1 = appended N times to weight BM25. Affects the retrieval query only, "
            "never the query sent to the LLM."
        ),
    )

    p.add_argument(
        "--entity-filter",
        dest="entity_filter_mode",
        default="auto",
        choices=["none", "yaml", "auto"],
        help=(
            "Source of the Qdrant source_path retrieval filter (AIStudio_875). Governs the "
            "ENTITY filter only — `keywords` are an independent BM25 channel forwarded in ALL modes. "
            "none = no filter (all firms eligible); "
            "yaml = use the question file's entity_filter field (hand-fed scaffold); "
            "auto = IGNORE the question file's entity_filter and instead detect entities from the "
            "query, mapping them to source_path tokens via the entity KB (DEFAULT). Requires a "
            "reachable KB for the corpus; if none loads, auto applies no filter. Replaces --augment-from."
        ),
    )

    p.add_argument(
        "--canonical",
        dest="canonical_exact",
        action="store_true",
        help=(
            "EXACT REPRODUCTION of the audited reference runs: every run in "
            "benchmarks/batch/bench_canonical.yaml with its PINNED model, unchanged. This is the "
            "comparability path — use it to reproduce or extend published numbers. On a machine that "
            "cannot fit the pinned model the fit gate applies (see --fit-policy)."
        ),
    )
    p.add_argument(
        "--batch",
        dest="canonical",
        action="store_true",
        help=(
            "Run the reference question sets against THIS machine. Bare --batch runs every set twice "
            "— once on the smallest installed model and once on the largest that fits — so a machine "
            "is characterised across its own tier range. Narrow it with --model <name|largest|smallest>. "
            "Reports are written per run into benchmarks/<corpus>/reports/ and name their model."
        ),
    )
    p.add_argument(
        "--batch-id",
        "--canonical-id",
        dest="canonical_id",
        default=None,
        metavar="ID",
        help="With --batch, run only the single run whose id matches (e.g. --batch-id C).",
    )

    p.add_argument(
        "--no-ollama-restart",
        action="store_true",
        help=(
            "Skip the clean memory baseline and the mid-sweep model reload. By default bench stops "
            "resident models before question 1 and reloads when free memory falls below "
            "--mem-floor-pct, so a run is not distorted by whatever was loaded before it."
        ),
    )
    p.add_argument(
        "--emulate-ram",
        type=float,
        default=None,
        metavar="GB",
        help="Run as if this machine had GB of RAM (e.g. 24). Wires the difference so memory "
             "scarcity is real, not simulated — the only way to reproduce a small machine's "
             "behaviour on a large one. Released when the run ends. Minimum 8.",
    )
    p.add_argument(
        "--mem-floor-pct",
        type=float,
        default=35.0,
        help=(
            "Free-memory %% below which bench reloads the model mid-sweep to reclaim accumulated "
            "per-question working memory (default: 35)."
        ),
    )
    p.add_argument(
        "--mem-track",
        dest="mem_track",
        action=argparse.BooleanOptionalAction,
        default=True,
        help=(
            "Show free memory per question (`mem 91%%=91%%`). Default ON while AIStudio_1037 (sweep "
            "self-starvation) is open; --no-mem-track hides the column. The run-tail memory recap and "
            "the JSON record are written regardless — a memory warning must never hide behind a flag."
        ),
    )
    p.add_argument(
        "--fit-policy",
        dest="fit_policy",
        default=None,
        choices=["skip", "downshift", "force"],
        help=(
            "AIStudio_1020 — what to do when a run's model WON'T FIT this machine's memory (the API "
            "fit guard returns BLOCK; e.g. gemma3:27b on a 24GB box loads then hangs). "
            "skip = do not run it (logged as a loud SKIP, never a silent gap); "
            "downshift = auto-switch to the recommended fitting model; "
            "force = run anyway (it may stop responding and you would need to restart). "
            "If OMITTED and a run is BLOCKed, bench stops and offers (r)etry-after-freeing-memory, "
            "(d)owngrade-to-a-fitting-model, or Enter=stop — it never silently runs the too-big model "
            "(requires a terminal; a fully non-interactive run fails closed). FIT/WARN models, and "
            "runs with no explicit --model, are unaffected."
        ),
    )

    p.add_argument(
        "--dry-run",
        dest="dry_run",
        action="store_true",
        help=(
            "AIStudio_1012 — with --batch, print the resolved run set (corpus × model × scope × "
            "questions) from bench_canonical.yaml and exit WITHOUT executing the suite. Use it to "
            "confirm what a batch will run before committing the hours. (Without --batch it stops "
            "with a notice rather than running a single job.)"
        ),
    )

    return p.parse_args()


# ── Load questions ────────────────────────────────────────────────────────────

DEFAULT_QUESTIONS = [
    {
        "id": "goldman_ai_risk",
        "description": "Goldman Sachs AI risk — firm filter",
        "query": "What does Goldman Sachs say about the risks of artificial intelligence?",
        "corpus": None,  # uses CLI --corpus
        "firm": "Goldman Sachs",
        "year": None,
        "expected_keywords": ["artificial intelligence", "AI", "risk", "Goldman"],
        "notes": "Should return Goldman-specific AI risk disclosure",
    },
    {
        "id": "jpmorgan_cybersecurity",
        "description": "JPMorgan cybersecurity risk — firm filter",
        "query": "How does JPMorgan Chase describe their cybersecurity risk management?",
        "corpus": None,
        "firm": "JPMorgan Chase",
        "year": None,
        "expected_keywords": ["cybersecurity", "JPMorgan", "risk"],
        "notes": "Should return JPMorgan cybersecurity section",
    },
    {
        "id": "morgan_stanley_model_risk",
        "description": "Morgan Stanley model risk — firm filter",
        "query": "What is Morgan Stanley's approach to model risk?",
        "corpus": None,
        "firm": "Morgan Stanley",
        "year": None,
        "expected_keywords": ["model risk", "Morgan Stanley"],
        "notes": "Should return model risk governance section",
    },
    {
        "id": "goldman_ai_committee",
        "description": "Goldman AI governance committee — firm filter",
        "query": "Does Goldman Sachs have an AI governance committee and what does it do?",
        "corpus": None,
        "firm": "Goldman Sachs",
        "year": None,
        "expected_keywords": ["Artificial Intelligence", "committee", "governance"],
        "notes": "Should mention Firmwide Artificial Intelligence Risk and Controls Committee",
    },
    {
        "id": "cross_corpus_ai_governance",
        "description": "Cross-corpus AI governance — no filter",
        "query": "Which financial firms have dedicated AI governance committees?",
        "corpus": None,
        "firm": None,
        "year": None,
        "expected_keywords": ["AI", "committee", "governance"],
        "notes": "No firm filter — tests cross-corpus retrieval quality",
    },
    {
        "id": "bofa_climate_risk",
        "description": "Bank of America climate risk — firm filter",
        "query": "How does Bank of America describe climate risk in their annual report?",
        "corpus": None,
        "firm": "Bank of America",
        "year": None,
        "expected_keywords": ["climate", "risk", "Bank of America"],
        "notes": "Should return climate risk section",
    },
    {
        "id": "goldman_2026_revenue",
        "description": "Goldman 2025 revenue — firm + year filter",
        "query": "What were Goldman Sachs total revenues in 2025?",
        "corpus": None,
        "firm": "Goldman Sachs",
        "year": "2026",  # filing year
        "expected_keywords": ["revenue", "billion", "2025"],
        "notes": "Tests year filter combined with firm filter",
    },
    {
        "id": "latency_test",
        "description": "Simple factual — latency baseline",
        "query": "What is Goldman Sachs?",
        "corpus": None,
        "firm": "Goldman Sachs",
        "year": None,
        "expected_keywords": ["Goldman Sachs", "bank", "financial"],
        "notes": "Simple query for latency baseline measurement",
    },
]


def load_questions(path: str | None, corpus: str = "sec_10k") -> list[dict]:
    """
    Load benchmark questions from a file or auto-detect based on corpus name.

    Priority:
    1. Explicit --questions path (JSONL or JSON)
    2. Auto-detect: data/demo/demo_questions.json for demo corpus
    3. Fallback: DEFAULT_QUESTIONS (sec_10k hardcoded set)
    """
    # AIStudio_618b (v2.0.11): stem expansion — try multiple filename patterns.
    # Allows short stems: --questions basic → esef_banks_basic_questions.yaml
    # Resolution order (first match wins):
    #   1. {corpus}_{stem}_questions.yaml          — corpus-prefixed shorthand
    #   2. {stem}_questions.yaml                   — bare stem with _questions suffix
    #   3. {stem}.yaml                             — literal (legacy, full filename stem)
    # (v2.4.0: dropped the scope-keyed candidate — --scope is a firm filter, not a
    #  question-file selector.)
    # An empty --questions is the documented way to ask for the corpus default set. argparse
    # hands us "" rather than None, so test truthiness — `is not None` sent "" into stem
    # resolution and hard-failed on a path built from an empty string.
    if path and "/" not in path and "\\" not in path and "." not in path:
        script_dir_stem = Path(__file__).parent
        # v2.8.0: named question subsets live in benchmarks/<corpus>/questions/ (mirrors
        # data/corpora/<corpus>/scopes/). Search there first; flat <corpus>/ kept for
        # back-compat. Empty stem (path is None) is handled below → corpus default superset.
        candidates = [
            script_dir_stem / corpus / "questions" / f"{corpus}_{path}_questions.yaml",
            script_dir_stem / corpus / "questions" / f"{path}_questions.yaml",
            script_dir_stem / corpus / f"{corpus}_{path}_questions.yaml",
            script_dir_stem / corpus / f"{path}_questions.yaml",
            script_dir_stem / corpus / f"{path}.yaml",
        ]
        matched = next((c for c in candidates if c.exists()), None)
        if matched:
            path = str(matched)
        else:
            # v2.8.0: a NAMED stem that does not resolve is a HARD ERROR — never silently
            # fall back to the default set (silent-failure HALT rule). Empty stem still
            # resolves to the corpus default superset via the path-is-None branch below.
            tried = "\n      ".join(str(c) for c in candidates)
            raise SystemExit(
                f"  ❌ Questions stem '{path}' did not resolve for corpus '{corpus}'.\n"
                f"    Named question sets live in benchmarks/{corpus}/questions/ "
                f"as {corpus}_<stem>_questions.yaml.\n"
                f"    Tried:\n      {tried}"
            )

    # Auto-detect corpus question file if no explicit path given
    # Priority: {corpus}_questions.yaml > {corpus}_questions.json > DEFAULT_QUESTIONS
    if path is None:
        script_dir = Path(__file__).parent
        repo_root = script_dir.parent
        # Search order: benchmarks/{corpus}/ first, then data/corpora/{corpus}/
        search_roots = [
            script_dir / corpus,  # benchmarks/{corpus}/
            repo_root / "data" / "corpora" / corpus,  # data/corpora/{corpus}/
        ]
        found = None
        for search_root in search_roots:
            for ext in (".yaml", ".yml", ".json"):
                candidate = search_root / f"{corpus}_questions{ext}"
                if candidate.exists():
                    found = candidate
                    break
            if found:
                break
        if found:
            path = str(found)
            pass  # path shown in header
        else:
            _QUESTIONS_NOTE.append(f"No questions file for '{corpus}' — using built-in defaults.")
            return DEFAULT_QUESTIONS

    if path is None:
        return DEFAULT_QUESTIONS

    p = Path(path)
    if not p.exists():
        print(f"Questions file not found: {path} — using defaults")
        return DEFAULT_QUESTIONS

    questions = []
    with p.open() as f:
        content_str = f.read().strip()

    # Support YAML, JSON array, and JSONL formats
    if p.suffix.lower() in (".yaml", ".yml"):
        # YAML format: list of topic blocks with questions
        if not _YAML_AVAILABLE:
            print("   pyyaml not installed — pip install pyyaml")
            return DEFAULT_QUESTIONS
        raw = _yaml.safe_load(content_str)
        # ── Schema validation guard ──────────────────────────────────────────────
        # Expected: list of topic-blocks, each: {topic: str, questions: [...]}
        # Common mistake: flat list of question dicts (topic as a field, not a wrapper).
        _schema_ok = (
            isinstance(raw, list)
            and len(raw) > 0
            and isinstance(raw[0], dict)
            and "questions" in raw[0]
        )
        if not _schema_ok:
            _hint = ""
            if isinstance(raw, list) and len(raw) > 0 and isinstance(raw[0], dict) and "question" in raw[0]:
                _hint = (
                    "\n   Hint: your file looks like a flat list of question dicts. "
                    "Wrap them in topic blocks:\n"
                    "     - topic: \"My Topic\"\n"
                    "       questions:\n"
                    "         - id: my_q\n"
                    "           question: \"...\"\n"
                    "           keywords: [kw1, kw2]"
                )
            _ref = "benchmarks/sec_10k/questions/sec_10k_frontier_questions.yaml"
            print(
                f"\n❌  Questions file schema error: {p}\n"
                f"    Expected a list of topic-blocks:\n"
                f"      - topic: \"Topic Name\"\n"
                f"        questions:\n"
                f"          - id: question_id\n"
                f"            question: \"Your question text?\"\n"
                f"            keywords: [kw1, kw2]\n"
                f"    Reference: {_ref}{_hint}\n"
            )
            return DEFAULT_QUESTIONS
        # ────────────────────────────────────────────────────────────────────────
        for topic_block in raw:
            topic = topic_block.get("topic", "General")
            for q in topic_block.get("questions", []):
                qid = q.get("id", q.get("question", "")[:40].lower().replace(" ", "_"))
                questions.append(
                    {
                        "id": qid,
                        "description": q.get("question", ""),
                        "query": q.get("question", ""),
                        "corpus": q.get("corpus", None),
                        "firm": q.get("firm", None),
                        "year": q.get("year", None),
                        "keywords": q.get("keywords", []),
                        "entity_filter": q.get("entity_filter", None),
                        "notes": q.get("notes", topic),
                        "topic": topic,
                        "language": q.get("language", "en"),
                        # v1.2 fields (optional, backward compatible)
                        "question_language": q.get("question_language", "en"),
                        "answer_location": q.get("answer_location", None),
                        "section_count": q.get("section_count", None),
                        "data_type": q.get("data_type", None),
                        "difficulty": q.get("difficulty", None),
                        "entity_count": q.get("entity_count", None),
                    }
                )
    elif content_str.startswith("["):
        # JSON array format: [{topic, questions: [...]}, ...]
        raw = json.loads(content_str)
        for topic_block in raw:
            topic = topic_block.get("topic", "General")
            for q in topic_block.get("questions", []):
                questions.append(
                    {
                        "id": q.lower().replace(" ", "_")[:40],
                        "description": q,
                        "query": q,
                        "corpus": None,
                        "firm": None,
                        "year": None,
                        "keywords": [],
                        "notes": topic,
                    }
                )
    else:
        # JSONL format: one question object per line
        for line in content_str.splitlines():
            line = line.strip()
            if line:
                questions.append(json.loads(line))

    pass  # count shown in header
    return questions


# ── Run single benchmark query ────────────────────────────────────────────────


def run_query(
    *,
    api: str,
    query: str,
    corpus: str,
    top_k: int,
    temperature: float,
    model: str | None,
    firm: str | None,
    year: str | None,
    hybrid_alpha: float | None = None,
    min_score: float | None = None,
    entity_filter: list[str] | None = None,
    allowed_source_paths: list[str] | None = None,
    keywords: list[str] | None = None,
    query_expansion: int = 1,
    entity_filter_mode: str = "auto",
    timeout: int = 120,
) -> dict:
    import urllib.request

    payload: dict = {
        "query": query,
        "corpus": corpus,
        "top_k": top_k,
        "temperature": temperature,
        "query_expansion": query_expansion,
        "entity_filter_mode": entity_filter_mode,
    }
    if model:
        payload["model"] = model
    if firm:
        payload["firm"] = firm
    if year:
        payload["year"] = year
    if min_score is not None:
        payload["min_score"] = min_score
    if entity_filter:
        payload["entity_filter"] = entity_filter
    if allowed_source_paths:
        payload["allowed_source_paths"] = allowed_source_paths  # AIStudio_882: scope firm-boundary
    if hybrid_alpha is not None:
        payload["hybrid_alpha"] = hybrid_alpha
    if keywords:
        payload["keywords"] = keywords

    body = json.dumps(payload).encode()
    req = urllib.request.Request(
        f"{api}/ask",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            elapsed = time.perf_counter() - t0
            data = json.loads(resp.read())
            return {"ok": True, "elapsed_sec": round(elapsed, 2), "data": data}
    except Exception as e:
        elapsed = time.perf_counter() - t0
        return {"ok": False, "elapsed_sec": round(elapsed, 2), "error": str(e)}


# ── Evaluate result ───────────────────────────────────────────────────────────


# Refusal phrases — keywords found inside these do not count as substantive keyword hits.
# Expanded from observed benchmark failures where model says "no information about X"
# and X happens to be a required keyword — mechanically passing but substantively failing.
_REFUSAL_PHRASES = [
    "no information available",
    "no relevant information",
    "sources do not contain",
    "sources do not address",
    "cannot find any information",
    "not found in the provided",
    "no data available",
    "unfortunately, there is no",
    "no direct mention of",
    "the documents primarily discuss",
    "i cannot find specific information",
    "based on general knowledge",
    "based on my general knowledge",
    "is not mentioned in",
    "i do not see any information about",
    "there is no mention of",
    "purely speculative and not based on actual data",
    "the available sources do not",
    "absent from the available sources",
    "does not contain information about",
    "no sources provided",
    "not explicitly stated",
    "not explicitly mentioned",
    "the provided sources do not",
    "the sources do not provide",
    "based on the provided",
]


def _strip_refusal_context(answer: str) -> str:
    """
    Remove sentences containing refusal phrases from the answer before keyword
    checking. This prevents keywords that appear in 'no information about X'
    phrases from counting as substantive keyword hits.
    """
    sentences = answer.split(".")
    clean = []
    for sentence in sentences:
        if not any(phrase in sentence.lower() for phrase in _REFUSAL_PHRASES):
            clean.append(sentence)
    return ".".join(clean)


def _normalize_text(s: str) -> str:
    """
    Normalize text for keyword matching:
    - Strip accents (Société → Societe, Crédit → Credit)
    - Normalize hyphens (non-performing → non performing)
    - Lowercase
    Applied to both answer text and keywords before comparison.
    Prevents false negatives from accent/hyphen variants (AIStudio_828).
    """
    import unicodedata
    # Strip accents
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")
    # Normalize hyphens to spaces
    s = s.replace("-", " ")
    return s.lower()


def _groundedness(answer: str, context: list[dict] | None) -> float | None:
    """Fraction of the answer's distinctive words that actually appear in the retrieved chunks.

    AIStudio_1014 / _1038 follow-up. A zero-citation answer is currently scored RED, which reads as
    "wrong" — but `digital_banking_strategy` (2026-07-18, Beast) proved that shape can be fully
    grounded and merely un-tagged: every distinctive phrase in the answer appeared verbatim in the
    18 retrieved chunks. Conflating "forgot to attribute" with "invented it" overstates the failure
    and is exactly what BENCH_HARNESS §179 warns against.

    Deliberately crude — a lexical overlap, not entailment. It cannot prove faithfulness; it CAN
    separate an answer built from the context from one built from nowhere, which is the distinction
    that changes the rating. None when there is no context to check against.
    """
    if not context or not answer:
        return None
    blob = " ".join((c.get("content") or "") for c in context).lower()
    if not blob:
        return None
    # content words only: short/common tokens carry no evidence either way
    words = [w for w in re.findall(r"[a-z]{5,}", answer.lower()) if w not in _STOPISH]
    if not words:
        return None
    return round(sum(1 for w in set(words) if w in blob) / len(set(words)), 3)


_STOPISH = {"their", "these", "those", "which", "there", "where", "would", "could", "should",
            "about", "other", "using", "based", "while", "during", "across", "within", "through"}


def _model_is_resident(model: str | None) -> bool:
    """True when the model is ALREADY loaded in Ollama.

    AIStudio_1037 — the decisive correction. The fit guard asks "is there room to LOAD this model?".
    Once the model is resident that question is already answered: the memory it needs is memory it
    is currently occupying, and free memory is low precisely BECAUSE the model is loaded. Applying a
    load-time test to a running model blocks questions that would have succeeded — observed live on
    24GB, where the model answered fine at 25% free and was then refused at 23%.
    """
    if not model:
        return False
    try:
        out = subprocess.run(["ollama", "ps"], capture_output=True, text=True, timeout=10)
        return any(line.split() and line.split()[0] == model for line in out.stdout.splitlines()[1:])
    except Exception:
        return False


def _total_ram_gb() -> float:
    """Physical RAM in GB, or 0 if it cannot be determined (callers then skip size-aware logic)."""
    try:
        out = subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True, timeout=5)
        return int(out.stdout.strip()) / 1e9
    except Exception:
        return 0.0


def _model_need_gb(api: str, model: str | None) -> float | None:
    """Free memory (GB) this model needs to keep answering, or None if unknown.

    AIStudio_1059. The threshold is the model's OWN footprint, not a share of the machine.
    Measured 2026-07-19 (gemma3:12b, 10GB): each question consumed 7.7-10.3GB and every
    question answered with 11.5-12.8GB free — so footprint is the working-set figure, which
    makes sense since KV cache scales with layers x heads, i.e. with parameter count.

    A percentage cannot express this. Under --emulate-ram it is a share of PHYSICAL RAM while
    the run sees only the emulated amount, so the same "35%" means different things on every
    machine and nothing at all on an emulated one.
    """
    if not model:
        return None
    try:
        for m in _installed_generative(api):
            if m.get("id") == model and m.get("gb"):
                return float(m["gb"]) * 1.15   # a little above raw, so a reload has room to land
    except Exception:
        pass
    return None


def _ollama_stop_all(exclude: str | None = None) -> list[str]:
    """Stop resident Ollama models, returning the names stopped.

    AIStudio_1037. A sweep launched while a previous model is still loaded starts with that model's
    memory already gone, so on a constrained machine it blocks questions that would otherwise have
    run — the benchmark ends up measuring the leftovers of whatever ran before it. Clearing first is
    not a tip; it is the zero point of the measurement.
    """
    stopped: list[str] = []
    try:
        out = subprocess.run(["ollama", "ps"], capture_output=True, text=True, timeout=10)
        for line in out.stdout.splitlines()[1:]:
            parts = line.split()
            name = parts[0] if parts else ""
            # embedding models are tiny; reloading them costs more than it frees
            if not name or "embed" in name or name == exclude:
                continue
            subprocess.run(["ollama", "stop", name], capture_output=True, timeout=20)
            stopped.append(name)
    except Exception:
        pass
    return stopped


def _is_guard_block(result: dict) -> bool:
    """True when /ask returned the fit guard's advisory INSTEAD of running the model.

    AIStudio_1038. The guard answers `ok: true` in near-zero time with a fixed advisory text — so
    a naive grader scores it RED and it reads as a quality failure when the model never ran at all.
    Two independent signals, both required, so a genuinely fast real answer is never misclassified:
    the advisory phrasing, AND a latency no generation could achieve.
    """
    if not result.get("ok"):
        return False
    ans = ((result.get("data") or {}).get("answer") or "")
    if "won't fit in memory" not in ans:
        return False
    return (result.get("elapsed_sec") or 0) < 1.0


def evaluate(result: dict, expected_keywords: list[str],
             entity_filter: list[str] | None = None) -> dict:
    if _is_guard_block(result):
        # AIStudio_1038 — the machine declined to run this question. Not a model failure; scoring it
        # RED conflates a memory event with a quality defect and makes the pass rate meaningless.
        return {
            "pass": False,
            "rating": "BLOCKED",
            "score": None,
            "reason": "Fit guard declined to run: not enough free memory for this model.",
            "keyword_pass": False,
            "citation_count": 0,
            "citation_pass": False,
            "citation_density": 0.0,
            "low_citation_density": False,
            "no_info_signal": False,
            "missing_keywords": [],
            "entity_coverage": None,
            "entities_missing": [],
            "cited_sources": [],
        }
    if not result["ok"]:
        return {
            "pass": False,
            "rating": "RED",          # AIStudio_941: a failed/timed-out request is a RED, not a blank — the old branch omitted rating (+ score/keyword_pass/entity_coverage/entities_missing), so timeouts undercounted in reports and any renderer reading result["score"] KeyError'd
            "score": 0.0,
            "reason": f"Request failed: {result['error']}",
            "keyword_pass": False,
            "citation_count": 0,
            "citation_pass": False,
            "citation_density": 0.0,
            "low_citation_density": False,
            "no_info_signal": False,
            "missing_keywords": [],
            "entity_coverage": None,
            "entities_missing": [],
            "cited_sources": [],
        }

    data = result["data"]
    answer = (data.get("answer") or "").lower()
    answer_normalized = _normalize_text(data.get("answer") or "")
    citations = data.get("citations") or []
    has_citations = data.get("has_citations", False)

    # AIStudio_796 fix (a): 0 citations always fails — no citation means either
    # hallucination or refusal. Never pass a 0-citation answer regardless of keywords.
    citation_pass = has_citations and len(citations) > 0

    # Check for no-information signal
    no_info_signal = any(phrase in answer_normalized for phrase in _REFUSAL_PHRASES)

    # AIStudio_796 fix (b): keyword check on substantive content only.
    # Strip sentences containing refusal phrases before checking keywords —
    # prevents "no information about JPMorgan" from counting as a JPMorgan keyword hit.
    # AIStudio_828: normalize accents + hyphens before comparison.
    substantive_normalized = _normalize_text(_strip_refusal_context(data.get("answer") or ""))
    missing = [kw for kw in expected_keywords if _normalize_text(kw) not in substantive_normalized]
    keyword_pass = len(missing) == 0

    # AIStudio_813: citation density = citations / answer sentences.
    answer_sentences = max(1, len([s for s in answer.split(".") if s.strip()]))
    citation_density = round(len(citations) / answer_sentences, 3)
    low_density = citation_density < 0.1 and answer_sentences > 3

    # AIStudio_813: entity coverage = fraction of entity_filter tokens that appear
    # in at least one cited source filename. Catches "passes on keyword but wrong firm cited".
    # entity_filter tokens are source_path substrings (e.g. "JPMorgan", "Citigroup").
    # cited_sources are bare filenames. Match: any token in any filename (case-insensitive).
    if entity_filter and citations:
        cited_fnames = " ".join(c.get("source", "").split("/")[-1] for c in citations).lower()
        covered = sum(1 for token in entity_filter if token.lower() in cited_fnames)
        entity_coverage = round(covered / len(entity_filter), 2)
        entities_missing = [t for t in entity_filter if t.lower() not in cited_fnames]
    else:
        entity_coverage = None
        entities_missing = []

    # AIStudio_796 fix (a): explicit 0-citation guard — belt and suspenders.
    if not citation_pass:
        return {
            "pass": False,
            "rating": "RED",          # AIStudio_878: no citations → always RED
            "score": 0.0,
            "keyword_pass": keyword_pass,
            "citation_pass": False,
            "no_info_signal": no_info_signal,
            "missing_keywords": missing,
            "citation_count": 0,
            "citation_density": 0.0,
            "low_citation_density": False,
            "entity_coverage": entity_coverage,
            "entities_missing": entities_missing,
            "cited_sources": [],
        }

    # AIStudio_796 fix (c): no_info_signal only penalizes when citations are absent.
    # When the model has citations it found substantive content — hedging about
    # missing firms ("sources do not address Wells Fargo") is honest partial coverage,
    # not a failure. Only fire no_info_signal as a hard fail when citation_count == 0.
    effective_no_info = no_info_signal and not citation_pass

    # AIStudio_878 — amber rating + weighted score (keyword demoted from verdict to signal).
    _ec = entity_coverage if entity_coverage is not None else 1.0  # no filter active → neutral
    if (not citation_pass) or effective_no_info or (entity_coverage is not None and entity_coverage == 0.0):
        rating = "RED"
    elif keyword_pass and not low_density and _ec >= 0.5:
        rating = "GREEN"
    else:
        rating = "AMBER"
    score = round(max(0.0,
        0.45 * (1.0 if citation_pass else 0.0)
        + 0.25 * _ec
        + 0.15 * (1.0 if keyword_pass else 0.0)
        + 0.15 * (0.0 if low_density else 1.0)
        - (0.5 if effective_no_info else 0.0)), 3)

    return {
        "pass": keyword_pass and citation_pass and not effective_no_info,
        "rating": rating,
        "score": score,
        "keyword_pass": keyword_pass,
        "citation_pass": citation_pass,
        "no_info_signal": effective_no_info,
        "missing_keywords": missing,
        "citation_count": len(citations),
        "citation_density": citation_density,
        "low_citation_density": low_density,
        "entity_coverage": entity_coverage,
        "entities_missing": entities_missing,
        "cited_sources": [c.get("source", "").split("/")[-1] for c in citations],
    }


# ── Write BENCHMARK_FINDINGS.md ───────────────────────────────────────────────


def _file_sha8(path) -> str:
    """Short content hash of the question file — pins the exact set used (label-drift-proof)."""
    try:
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:8]
    except Exception:
        return "—"


def write_markdown(results: list[dict], args: argparse.Namespace, output_path: Path,
                   *, scope_firms: list[str] | None = None,
                   questions_label: str | None = None,
                   questions_sha: str | None = None) -> None:
    md_path = output_path.with_suffix(".md")
    passed = sum(1 for r in results if r["eval"]["pass"])
    total = len(results)
    # AIStudio_1071: mirror the console (AIStudio_1038) — a BLOCKED question never ran, so it must be
    # excluded from BOTH the latency average and the pass denominator. write_markdown previously
    # divided latency by `total` and computed "passed/total", and omitted BLOCKED from the rating
    # line entirely. On an all-blocked constrained run that produced "0/10 (0%)" and "0.0s" — a
    # memory event misreported as a catastrophic quality result. One detection logic, shared with
    # the console Summary: rating == "BLOCKED".
    _timed = [r for r in results if r["result"]["ok"] and r["eval"].get("rating") != "BLOCKED"]
    avg_latency = (sum(r["result"]["elapsed_sec"] for r in _timed) / len(_timed)) if _timed else None
    _greens = sum(1 for r in results if r["eval"].get("rating") == "GREEN")
    _ambers = sum(1 for r in results if r["eval"].get("rating") == "AMBER")
    _reds = sum(1 for r in results if r["eval"].get("rating") == "RED")
    _blocked = sum(1 for r in results if r["eval"].get("rating") == "BLOCKED")
    _scored = total - _blocked

    lines = [
        "# AIStudio — Benchmark Findings",
        f"*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}*",
        "",
        "## Configuration",
        f"- **Corpus:** `{args.corpus}`",
        f"- **Scope:** {(args.scope + f' — {len(scope_firms or [])} firm(s): ' + ', '.join(scope_firms or [])) if args.scope else 'none (full corpus)'}",
        f"- **Base Top K:** {args.top_k} (effective K may be higher for multi-entity queries)",
        f"- **Temperature:** {args.temperature}",
        *([ f"- **Alpha:** {args.alpha}" ] if args.alpha is not None else []),
        *([ f"- **Min Score:** {args.min_score}" ] if args.min_score is not None else []),
        f"- **Model:** {args.model or 'API default'}",
        f"- **API:** {args.api}",
        f"- **Questions:** `{questions_label or '(default)'}`" + (f" · sha `{questions_sha}`" if questions_sha and questions_sha != '—' else ''),
        "",
        "## Summary",
        f"- **Questions:** {total}" + (f" ({_scored} scored · {_blocked} BLOCKED)" if _blocked else ""),
        "- **Passed (binary):** " + (f"{passed}/{_scored} ({round(100 * passed / _scored)}%)"
                                     if _scored else f"— (0 of {total} scored; all BLOCKED)"),
        f"- **Rating (AIStudio_878):** 🟢 {_greens} GREEN · 🟡 {_ambers} AMBER · 🔴 {_reds} RED"
        + (f" · ⚫ {_blocked} BLOCKED" if _blocked else ""),
        "- **Avg latency:** " + (f"{round(avg_latency, 1)}s" if avg_latency is not None
                                 else "n/a — no question ran"),
        "",
        "## Infrastructure",
        "- Vector store: Qdrant 1.17.0 (Apple Silicon, local)",
        "- Embedding model: nomic-embed-text (768 dimensions, cosine similarity)",
        "- Reranker: CrossEncoder ms-marco-MiniLM-L-6-v2",
        f"- Corpus: `{args.corpus}` (see corpus stats in UI)",
        "",
        "## Results",
        "",
        "| # | Description | Latency | Pass | Citations | Notes |",
        "|---|-------------|---------|------|-----------|-------|",
    ]

    for i, r in enumerate(results, 1):
        q = r["question"]
        ev = r["eval"]
        res = r["result"]
        status = {"GREEN": "🟢", "AMBER": "🟡", "RED": "🔴", "BLOCKED": "🔲"}.get(ev.get("rating"), "✅" if ev["pass"] else "❌")
        latency = f"{res['elapsed_sec']}s"
        cites = ", ".join(ev.get("cited_sources", []))[:40] or "—"
        _lang = q.get("language", "en")
        _lang_marker = " (*)" if _lang and _lang != "en" else ""
        _density_flag = " ⚠low-density" if ev.get("low_citation_density") else ""
        desc = q["description"] + _lang_marker
        lines.append(
            f"| {i} | {desc} | {latency} | {status} | {cites}{_density_flag} | {q.get('notes', '')} |"
        )

    lines += ["", "## Detailed Results", ""]

    for question_num, r in enumerate(results, 1):
        q = r["question"]
        ev = r["eval"]
        res = r["result"]
        _lang = q.get("language", "en")
        _lang_marker = " (*)" if _lang and _lang != "en" else ""
        lines += [
            "****",
            f"### {question_num}. {q['id']}{_lang_marker}",
            f"**Query:** {q['query']}",
            f"**Entity filter:** `{q.get('entity_filter') or 'none'}` | **Keywords sent:** `{q.get('keywords') or 'none'}`",
            f"**Retrieval query:** {res['data'].get('retrieval_query', q['query']) if res['ok'] else q['query']}",
            f"**Model:** `{res['data'].get('model_used', 'unknown') if res['ok'] else 'unknown'}` | **Latency:** {res['elapsed_sec']}s | **Pass:** {'✅' if ev['pass'] else '❌'} | **Citation density:** {ev.get('citation_density', '—')}{'  ⚠ low' if ev.get('low_citation_density') else ''}",
            "",
        ]
        if res["ok"]:
            answer = res["data"].get("answer", "")
            if args.full:
                display_answer = answer
            else:
                paragraphs = [p.strip() for p in answer.split("\n\n") if p.strip()]
                display_answer = "\n\n".join(paragraphs[:4])
                if len(paragraphs) > 4:
                    display_answer += "\n\n*[truncated — use --full for complete answer]*"
            lines += ["**Answer:**", ""]
            for line in display_answer.split("\n"):
                lines.append(f"> {line}" if line.strip() else ">")
            lines.append("")
        if res["ok"] and res["data"].get("citations"):
            lines += ["**Citations:**", ""]
            for c in res["data"].get("citations") or []:
                src = c.get("source", "").split("/")[-1]
                page = f" p.{c['page']}" if c.get("page") else ""
                lines.append(f"- [{c.get('index', '?')}] {src}{page}")
            lines.append("")
        if ev.get("missing_keywords"):
            lines.append(f"**Missing keywords:** {ev['missing_keywords']}")
        if ev.get("no_info_signal"):
            lines.append("**⚠ Model said 'no information' — possible retrieval miss**")
        if ev.get("low_citation_density"):
            lines.append(f"**⚠ Low citation density:** {ev['citation_density']} (correct answer, sparse attribution)")
        if ev.get("entity_coverage") is not None and ev["entity_coverage"] < 1.0:
            lines.append(f"**⚠ Entity coverage:** {ev['entity_coverage']} — uncited firms: {', '.join(ev.get('entities_missing', []))}")
        lines.append("")

    with open(md_path, "w") as f:
        f.write("\n".join(lines))
    # (No print here — the file is listed once, in the --- Reports section at the end.
    #  It used to print its own name mid-Summary, duplicating that listing.)


# ── Question filtering ────────────────────────────────────────────────────────


def filter_questions(
    questions: list[dict],
    *,
    topics: str | None,
    question_ids: str | None,
    lang_questions: list[str] | None,
) -> tuple[list[dict], list[str]]:
    """Filter questions by topics, question IDs, and/or question-language codes.

    All filters compose with AND. Returns (filtered_questions, applied_filter_descriptions).
    (v2.4.0: --subset/FIRM_SUBSETS removed — firm grouping is a --scope file now.
     --lang→--lang_questions: filters question_language, not the firm filing-language.)
    """
    applied: list[str] = []
    filtered = list(questions)

    # Filter by question IDs (most specific — apply first)
    if question_ids:
        wanted_ids = {qid.strip() for qid in question_ids.split(",") if qid.strip()}
        filtered = [q for q in filtered if q.get("id") in wanted_ids]
        applied.append(f"--question-ids ({len(wanted_ids)} IDs)")

    # Filter by the language the QUESTION is phrased in (question_language; default 'en').
    # NOT the firm filing-language — the EN/non-EN firm split is --scope's job.
    if lang_questions:
        wanted_langs = {lc.strip().lower() for lc in lang_questions if lc.strip()}
        filtered = [
            q for q in filtered
            if (q.get("question_language") or "en").lower() in wanted_langs
        ]
        applied.append(f"--lang-questions {' '.join(sorted(wanted_langs))}")

    # Filter by topics
    if topics:
        wanted_topics = {t.strip().lower() for t in topics.split(",") if t.strip()}
        filtered = [
            q for q in filtered
            if (q.get("topic", "") or q.get("notes", "")).lower() in wanted_topics
            or any(t in (q.get("topic", "") or q.get("notes", "")).lower() for t in wanted_topics)
        ]
        applied.append(f"--topics ({len(wanted_topics)} topics)")

    return filtered, applied


# ── Main ──────────────────────────────────────────────────────────────────────





def _installed_generative(api: str) -> list[dict]:
    """Every installed generative model, largest-footprint first, each annotated with its fit verdict.

    Superset of _fetch_fitting_models: this one keeps models that do NOT fit, because `smallest`
    is defined as the smallest INSTALLED model (the floor tier we want to measure), not the
    smallest that happens to fit right now.
    """
    try:
        import json as _json
        import urllib.request

        with urllib.request.urlopen(f"{api}/models", timeout=5) as resp:
            models = _json.loads(resp.read())
    except Exception:
        return []
    out = []
    for m in models:
        mid = m.get("id", "")
        if m.get("is_generative") is False or "embed" in mid.lower():
            continue
        fit = m.get("fit") or {}
        fp = fit.get("footprint_bytes") or 0
        out.append({"id": mid, "gb": (fp / 1e9 if fp else None), "verdict": fit.get("verdict")})
    out.sort(key=lambda x: (x["gb"] or 0), reverse=True)
    return out


def _resolve_batch_models(api: str, selector: str | None) -> list[str]:
    """Which model(s) a --batch invocation should run on. AIStudio_1040.

    None      → the 4x2 matrix: [smallest installed, largest that fits] (deduped if they coincide)
    'largest' → largest generative model that fits now
    'smallest'→ smallest INSTALLED generative model (deliberately not smallest-that-fits)
    <name>    → that model, verbatim; the existing per-run fit gate still applies
    """
    if selector and selector not in ("largest", "smallest"):
        return [selector]
    installed = _installed_generative(api)
    if not installed:
        return []
    fitting = [m for m in installed if m.get("verdict") in ("FIT", "WARN")]
    largest = fitting[0]["id"] if fitting else None
    smallest = installed[-1]["id"]
    if selector == "largest":
        return [largest] if largest else []
    if selector == "smallest":
        return [smallest]
    picks = [m for m in (smallest, largest) if m]
    return list(dict.fromkeys(picks))   # dedupe, preserve order


def _announce_runtime(n_runs: int, models: list[str], api: str) -> None:
    """Order-of-magnitude runtime estimate before committing hours. AIStudio_1040.

    Calibrated against measured runs, not assumed: gemma3:4b = 22 s/question on a real 24GB Mac,
    gemma3:12b = 19 s/question on a 128GB one. Those two numbers carry the whole lesson — the
    SMALLER model was SLOWER, because the machine dominates and model size barely predicts latency
    across hardware. So the floor does the work and the per-GB slope is a minor correction.

    The range is deliberately asymmetric (x0.8 to x2.5). A benchmark overruns far more often than
    it underruns — a cold load, one slow question, a mid-run reload — and a lower bound nobody can
    hit is worse than no lower bound. The point is 'minutes or hours?', not a promise.
    """
    _sizes = {m["id"]: (m["gb"] or 0) for m in _installed_generative(api)}

    def _per_q(model: str) -> float:
        # Roughly linear in model size rather than a two-bucket split: the old <9GB/>=9GB threshold
        # gave a 10GB and a 21GB model the SAME estimate, which is visibly wrong to anyone who has
        # run both. ~2.5 s per GB, floored at 8 s for the smallest models.
        return max(20.0, (_sizes.get(model, 0) or 6.0) * 1.25)

    per_q = sum(_per_q(m) for m in models) / max(len(models), 1)
    total_s = per_q * 10 * n_runs          # ~10 questions per run
    lo, hi = total_s * 0.8, total_s * 2.5

    def _fmt(sec: float) -> str:
        return f"{sec / 60:.0f} min" if sec < 5400 else f"{sec / 3600:.1f} h"

    print(f"• Estimated runtime: expect at least {_fmt(lo)}, allow {_fmt(hi)} "
          f"(~10 questions/run; cold loads and reloads push it up, never down).")


def run_canonical(args: argparse.Namespace) -> int:
    """Run the pinned canonical benchmark set (AIStudio_931).

    Reads benchmarks/batch/bench_canonical.yaml and executes each defined run via the
    normal single-run path (subprocess re-invocation of this script). Each sub-run
    writes its own report into benchmarks/<corpus>/reports/ under the standard
    benchmark_{corpus}_{model}_{timestamp}{filter_suffix} name (Naming STD §14) —
    nothing is renamed or copied. The canonical layer is pure orchestration: it only
    decides *which* runs execute. Returns a process exit code (0 = all runs ok).

    Ships safe: if the spec yaml is absent, prints guidance and returns 1 without side effects.
    """
    import subprocess

    import yaml

    script_dir = Path(__file__).resolve().parent
    # v2.8.1: canonical/batch spec relocated to benchmarks/batch/. Fall back to the legacy
    # flat benchmarks/bench_canonical.yaml so an un-migrated tree still runs.
    spec_path = script_dir / "batch" / "bench_canonical.yaml"
    if not spec_path.exists():
        legacy = script_dir / "bench_canonical.yaml"
        if legacy.exists():
            spec_path = legacy
    if not spec_path.exists():
        print(f"❌ Canonical spec not found: {spec_path}")
        print("   Create benchmarks/batch/bench_canonical.yaml (see TUTORIAL §5.9), then retry.")
        return 1

    spec = yaml.safe_load(spec_path.read_text()) or {}
    runs = spec.get("runs", []) or []
    default_model = spec.get("model")
    default_timeout = spec.get("timeout")   # AIStudio_941: top-level spec timeout default (mirrors default_model)

    if args.canonical_id is not None:
        runs = [r for r in runs if str(r.get("id")) == str(args.canonical_id)]
        if not runs:
            print(f"❌ No canonical run with id={args.canonical_id!r} in {spec_path.name}")
            return 1

    if not runs:
        print(f"❌ No runs defined in {spec_path.name}")
        return 1

    # AIStudio_1040 — model resolution.
    #   --canonical : reproduce EXACTLY (each run keeps its pinned model). Comparability path.
    #   --batch     : characterise THIS machine — bare = every run twice (smallest installed +
    #                 largest that fits); --model narrows it (name | largest | smallest).
    _sep("Batch")
    _exact = getattr(args, "canonical_exact", False)
    _batch_models: list[str] = []
    if not _exact:
        _batch_models = _resolve_batch_models(args.api, getattr(args, "model", None))
        if not _batch_models:
            print("❌ No generative model available to run the batch.")
            print("· Free memory, or install one:  ollama pull gemma3:4b")
            return 1
        _expanded = []
        for _r in runs:
            for _m in _batch_models:
                _rr = dict(_r)
                _rr["model"] = _m
                _rr["id"] = f"{_r.get('id', '?')}·{_m}"
                _expanded.append(_rr)
        runs = _expanded
        if len(_batch_models) == 1:
            _sel = getattr(args, "model", None)
            if _sel is None:
                print("• Smallest and largest resolve to the same model — running each set once.")
            print(f"• Model: {_batch_models[0]}")
        else:
            print(f"• Models: {' · '.join(_batch_models)}  (smallest installed + largest that fits)")

    # AIStudio_1012 — --dry-run: show the resolved run set and exit without executing the suite.
    if getattr(args, "dry_run", False):
        print(f"• dry-run — {len(runs)} run(s) resolved from {spec_path.name} (NOT executed):")
        for r in runs:
            _rid = r.get("id", "?")
            _m = r.get("model", default_model) or "API default"
            _bits = [f"corpus={r.get('corpus', '?')}", f"model={_m}"]
            if r.get("scope"):
                _bits.append(f"scope={r['scope']}")
            if r.get("questions"):
                _bits.append(f"questions={r['questions']}")
            if r.get("top_k") is not None:
                _bits.append(f"top_k={r['top_k']}")
            _t = r.get("timeout", default_timeout if default_timeout is not None else args.timeout)
            if _t is not None:
                _bits.append(f"timeout={_t}")
            print(f"  · {_rid}: " + "  ".join(_bits))
        # In the pinned (--canonical) path the model usually comes from the spec's top-level
        # `model:` rather than each run, so reading r["model"] alone yielded an empty list and the
        # longest run set silently printed no estimate at all.
        _est_models = _batch_models if (not _exact and _batch_models) else [
            m for m in (r.get("model", default_model) for r in runs) if m
        ]
        if _est_models:
            _announce_runtime(len(runs), _est_models, args.api)
        # (2) the memory policy applies to batch runs too — say so, as the single-run preview does.
        if args.no_ollama_restart:
            print("• Clean baseline: no — resident models left as they are (--no-ollama-restart)")
        else:
            _need = _model_need_gb(args.api, args.model)
            _thr = (f"below the {_need:.1f} GB this model needs" if _need
                    else "below what the chosen model needs (resolved per run)")
            print(f"• Clean baseline: yes — clear resident models before each run, and reload mid-run "
                  f"if free memory falls {_thr}")
        print(f"• {len(runs)} run(s) would execute → benchmarks/<corpus>/reports/. Re-run without --dry-run to execute.")
        return 0

    # (a) Open with the arc: what the batch consists of, before any of it scrolls past.
    print(f"• {len(runs)} runs → benchmarks/<corpus>/reports/")
    for _r in runs:
        _desc = _r.get("description") or _r.get("name") or ""
        _rid = _r.get("id", "?")
        print(f"  · {_rid}" + (f" — {_desc}" if _desc else ""))
    _est = _batch_models if (not _exact and _batch_models) else [
        m for m in (r.get("model", default_model) for r in runs) if m
    ]
    if _est:
        _announce_runtime(len(runs), _est, args.api)

    # AIStudio_1061 — BATCH PREFLIGHT. Resolve every run's model ONCE, here, against a machine
    # cleared of residents. Resolving inside the loop asked each run's fit question against a
    # machine still holding the PREVIOUS run's model: run 2 was refused 12b-it-qat for "only ~7GB
    # free" while 4b sat resident from run 1. That is rule 3 of the Memory Fit Checks Spec — check
    # and act must not be separated by anything that changes what was checked.
    #
    # It also fixes the interaction defect: a prompt 45 minutes into an unattended batch is the
    # same as a hang. Everything that needs asking is asked before the first run starts.
    failures = 0
    skipped = 0
    _plan: list[tuple[dict, str | None]] = []
    if any(r.get("model", default_model) for r in runs):
        print("--- Batch preflight")
        if not args.no_ollama_restart:
            print("▶ Clearing resident models so every run's fit is judged on the same machine...")
            _freed = _ollama_stop_all()
            if _freed:
                print(f"  ✅ Unloaded {len(_freed)}: {', '.join(_freed)}")
            else:
                print("  ✅ Nothing was loaded — the machine is already at its baseline.")
        for r in runs:
            rid = r.get("id", "?")
            model = r.get("model", default_model)
            if model:
                _act, _m = _resolve_fit_policy(args.api, str(model), args.fit_policy,
                                               context=f"run {rid}", indent="  ")
                if _act == "skip":
                    print(f"  ⚠ {rid}: SKIPPED — {model} won't fit this machine (--fit-policy).", file=sys.stderr)
                    skipped += 1
                    continue
                if _m != model:
                    print(f"  ℹ {rid}: {model} → {_m} (largest that fits)")
                model = _m
            _plan.append((r, model))
        print(f"  ✅ {len(_plan)} run(s) resolved" + (f", {skipped} skipped" if skipped else "") + ".")
    else:
        _plan = [(r, None) for r in runs]

    for _run_no, (r, _resolved_model) in enumerate(_plan, 1):
        rid = r.get("id", "?")
        # (b) a batch is a sequence of runs; mark where each one starts so the log is navigable.
        _rdesc = r.get("description") or r.get("name") or ""
        print(f"\u25b6 \u25b6 \u25b6  Run {_run_no} of {len(_plan)}: {rid}" + (f" — {_rdesc}" if _rdesc else ""))
        corpus = r.get("corpus")
        if not corpus:
            print(f"  ❌ run {rid}: missing 'corpus' — skipped")
            failures += 1
            continue
        model = _resolved_model   # AIStudio_1061: decided in the batch preflight above

        # Build the single-run argv — reuses the full single-run path verbatim.
        argv = [sys.executable, str(Path(__file__).resolve()), "--corpus", str(corpus)]
        if model:
            argv += ["--model", str(model)]
            argv += ["--fit-policy", "force"]  # AIStudio_1020: parent already applied the policy — child must not re-gate
        if r.get("top_k") is not None:
            argv += ["--top-k", str(r["top_k"])]
        if r.get("questions"):
            argv += ["--questions", str(r["questions"])]
        if r.get("scope"):
            argv += ["--scope", str(r["scope"])]
        if r.get("alpha") is not None:
            argv += ["--alpha", str(r["alpha"])]
        if r.get("min_score") is not None:
            argv += ["--min-score", str(r["min_score"])]
        # AIStudio_940/_941: propagate timeout to sub-runs. A bigger num_ctx (_958) slows generation, so
        # the 120s default can time out heavy multi-firm questions → HTTP failure → mechanical fail
        # (the likely cause of the Run C/D drop). Resolution mirrors model:: per-run spec `timeout:` wins,
        # else the top-level spec `timeout:`, else the parent invocation's --timeout (default 120) — so a
        # canonical run carries its own timeout without needing --timeout 300 on every invocation.
        _run_timeout = r.get("timeout", default_timeout if default_timeout is not None else args.timeout)
        if _run_timeout is not None:
            argv += ["--timeout", str(_run_timeout)]

        # AIStudio_1062 — "canonical" is wrong here: --batch runs THIS machine's models, not the
        # pinned canonical ones. Name the tier and the model instead, and state temperature — it is
        # a parameter of the run and was the one setting the banner never showed.
        _tier = ("largest model" if model == (_batch_models[-1] if _batch_models else None)
                 else "smallest model" if model == (_batch_models[0] if _batch_models else None)
                 else "model")
        _temp = r.get("temperature", args.temperature)
        _bits = [f"{_tier} ({model})" if model else str(corpus), str(corpus),
                 str(r.get("questions") or "default questions"),
                 f"K {r.get('top_k') or args.top_k}", f"T {_temp}"]
        print("• " + "  ·  ".join(_bits))
        # AIS_BENCH_CHILD=1 → child suppresses its own header (▶ banner IDs the run);
        # env spread inherits the parent's PYTHONPATH/venv. Output streams through.
        _child_env = {**os.environ, "AIS_BENCH_CHILD": "1"}
        _emu = getattr(args, "emulate_ram", None)
        if _emu:
            # RECORD, do not establish — the parent already holds the ballast (AIStudio_1061).
            _child_env["AIS_BENCH_EMULATED_GB"] = str(_emu)
        result = subprocess.run(argv, env=_child_env)
        if result.returncode != 0:
            print(f"  ❌ run {rid} failed (exit {result.returncode})")
            failures += 1
            continue

    ok = len(runs) - failures - skipped
    mark = "✅" if failures == 0 else "⚠"
    _skip_note = f", {skipped} skipped (won't fit)" if skipped else ""
    print(f"{mark} batch: {ok}/{len(_plan)} run(s) ok{_skip_note} → benchmarks/<corpus>/reports/")
    return 1 if failures else 0


# ── AIStudio_1020: memory-fit policy for bench runs ──────────────────────────────────────────
# bench asks the API's /models for the model's fit verdict (the ONE guard policy lives in
# app/model_fit.py — bench never re-derives the threshold) and applies --fit-policy. All advisory
# output goes to stderr so a `... | tee report.md` capture stays clean (CLI-Output STD precedent).
def _fetch_model_fit(api: str, model: str) -> dict | None:
    """The server-computed fit verdict {verdict, recommendation, reason} for `model`, or None when
    the API is unreachable / the model isn't listed / fit wasn't evaluated (guard then no-ops)."""
    if not model:
        return None
    try:
        import json as _json
        import urllib.request

        with urllib.request.urlopen(f"{api}/models", timeout=5) as resp:
            models = _json.loads(resp.read())
        for m in models:
            if m.get("id") == model:
                return m.get("fit")
    except Exception:
        return None
    return None


def _fetch_fitting_models(api: str, exclude: str = "") -> list[dict]:
    """Generative models that currently FIT (or WARN) this machine, largest-footprint first —
    the candidate set for the fit gate's downgrade picker. Each dict: {id, gb}. Embedding-only
    models and the too-big model itself (`exclude`) are omitted. [] on any API failure."""
    try:
        import json as _json
        import urllib.request

        with urllib.request.urlopen(f"{api}/models", timeout=5) as resp:
            models = _json.loads(resp.read())
    except Exception:
        return []
    out = []
    for m in models:
        mid = m.get("id", "")
        if mid == exclude or m.get("is_generative") is False or "embed" in mid.lower():
            continue
        fit = m.get("fit") or {}
        if fit.get("verdict") in ("FIT", "WARN"):
            fp = fit.get("footprint_bytes") or 0
            out.append({"id": mid, "gb": fp / 1e9 if fp else None})
    out.sort(key=lambda x: (x["gb"] or 0), reverse=True)  # largest-fitting-first
    return out


def _free_memory_gb() -> float | None:
    """Free memory in GB — the figure every user-facing memory message uses.

    Derived from the same memory_pressure reading as _free_memory_pct so it agrees with the
    API's fit guard, then multiplied by physical RAM. Under --emulate-ram this is still the
    true free GB, which is precisely why GB works where a percentage does not.
    """
    pct = _free_memory_pct()
    total = _total_ram_gb()
    if pct is None or not total:
        return None
    return pct / 100.0 * total


def _free_memory_pct() -> float | None:
    """System-wide free memory as a percentage, or None when unavailable.

    AIStudio_1037 instrumentation. Reads macOS `memory_pressure` — the SAME source the API's
    fit guard uses (api._available_memory_bytes), so the number printed here is the number the
    guard will decide on. Deliberately NOT psutil: psutil.available under-reports ~2.5x on
    macOS, which is the bug that made the guard false-block in the first place.

    Cheap enough to call per question (one subprocess, ~10ms). Returns None off-macOS or on any
    failure — instrumentation must never break a benchmark run.
    """
    try:
        out = subprocess.run(
            ["memory_pressure"], capture_output=True, text=True, timeout=5
        ).stdout
        m = re.search(r"free percentage:\s*(\d+)%", out, re.IGNORECASE)
        return float(m.group(1)) if m else None
    except Exception:
        return None


_QUESTIONS_NOTE: list[str] = []   # deferred note, rendered under ▶ Checking questions...


def _preflight_corpus(corpus: str) -> None:
    """Corpus + questions-file checks, INSIDE the Preflight section.

    These used to live in the wrapper (ais_bench.sh), which meant a failure aborted before
    bench.py ever ran — so the identity banner never printed, violating CLI-Output STD §2
    ("the very first line, unconditionally"). Owning them here keeps one banner, one
    Preflight section, and gives failures the same ❌ + guidance treatment as any other check.
    """
    repo = Path(__file__).resolve().parent.parent
    print("▶ Checking corpus...")
    uploads = repo / "data" / "corpora" / corpus / "uploads"
    if not uploads.is_dir():
        print(f"  ❌ Corpus '{corpus}' has no uploads/ directory — not yet ingested.", file=sys.stderr)
        print("  · Ingest documents first via the UI, then re-run.", file=sys.stderr)
        print("  · Usage: ais_bench --corpus <name> [--model <name>]  ·  ais_bench --help for all options", file=sys.stderr)
        sys.exit(1)
    docs = [f for f in uploads.iterdir() if f.is_file() and not f.name.startswith(".")]
    if not docs:
        print(f"  ❌ Corpus '{corpus}' has no documents in uploads/.", file=sys.stderr)
        print("  · Ingest documents first via the UI or an ais_ingest_* command.", file=sys.stderr)
        sys.exit(1)
    qfile = repo / "benchmarks" / corpus / f"{corpus}_questions.yaml"
    if not qfile.is_file():
        print(f"  ❌ No questions file for corpus '{corpus}'.", file=sys.stderr)
        print(f"  · Expected: benchmarks/{corpus}/{corpus}_questions.yaml", file=sys.stderr)
        _avail = sorted({p.parent.name for p in (repo / "benchmarks").glob("**/*_questions.yaml")})
        if _avail:
            print(f"  · Corpora with question sets: {', '.join(_avail)}", file=sys.stderr)
        sys.exit(1)
    print(f"  ✅ {corpus} ready — {len(docs)} document(s).")


def _fit_err(msg: str) -> None:
    print(f"❌ {msg}.", file=sys.stderr)


def _fit_warn(msg: str, indent: str = "") -> None:
    """A fit verdict answers the `▶ Checking model fit...` line above it, so it is a CHILD.

    CLI Output §1 (v1.6.0): indentation marks parent/child. `indent` is passed by callers that
    print the ▶ to stdout, so the pair stays visually joined; stderr is kept for the single-run
    path where the advisory must survive a `| tee` capture.
    """
    if indent:
        print(f"{indent}⚠ {msg}.")
    else:
        print(f"⚠ {msg}.", file=sys.stderr)


def _fit_info(msg: str) -> None:
    print(f"ℹ {msg}", file=sys.stderr)


def _resolve_fit_policy(api: str, model: str, policy: str | None, *, context: str = "", indent: str = "") -> tuple[str, str | None]:
    """Decide whether/how a run proceeds given its model's fit verdict and --fit-policy.

    Returns (action, effective_model): action 'run' → proceed (model may be a downshift substitute);
    action 'skip' → do not run this one. Only BLOCK triggers policy/gate; FIT/unknown → run; WARN →
    run with an advisory. Absent policy + BLOCK → [YES/n] gate on stdin; no terminal → fail closed.

    Output conforms to STD - AIStudio - CLI Output §2 (Activity Bundles): a `--- Preflight` section
    label, a `▶` action line, then `⚠`/`·`/`ℹ`/`❌` detail lines under it.
    """
    # --- Preflight  (section label per CLI Output STD §2). The wrapper (ais_bench.sh v1.10.0)
    # runs the corpus/questions checks SILENTLY and exports the resolved facts, so this single
    # section owns the whole preflight rather than the wrapper printing a competing one before
    # the identity banner.
    print(f"{indent}▶ Checking model fit ({model} vs available memory)...")
    fit = _fetch_model_fit(api, model)
    verdict = (fit or {}).get("verdict")
    # AIStudio_1037 — a model that is ALREADY resident needs no room to load into. The BLOCK verdict
    # answers "is there space to load this?", and once loaded, free memory is low precisely BECAUSE
    # the model occupies it. Applying the load-time test at batch level skipped whole runs on a 24GB
    # machine (C and D, "needs ~11 GB but only ~7 GB free") while that very model sat loaded and
    # answering. Check residency before honouring a BLOCK.
    if verdict == "BLOCK" and _model_is_resident(model):
        print(f"  ✅ {model} is already loaded — it does not need room to load again.")
        return ("run", model)
    if verdict == "WARN":
        _fit_warn(f"{model} is a tight fit for this machine's memory{(' (' + context + ')') if context else ''}; may slow or swap", indent=indent)
        return ("run", model)
    if verdict != "BLOCK":
        print(f"{indent}  ✅ {model} fits.")
        return ("run", model)  # FIT or unknown — fail-open; the API's own /ask preflight still backstops

    rec = (fit or {}).get("recommendation")
    reason = ((fit or {}).get("reason") or "won't fit this machine's memory").rstrip(".")
    label = f"{model}{(' [' + context + ']') if context else ''}"

    if policy == "force":
        _fit_warn(f"{label} {reason}; --fit-policy force → running anyway (may hang)", indent=indent)
        # AIStudio_1041: a forced oversize model usually wedges with its weights still resident, so
        # the NEXT run sees a machine with far less free memory and honestly skips everything. Say so
        # up front — the cleanup is one command and nobody guesses it from a downstream SKIP.
        print(f"{indent}  · If it runs out of memory it will stop responding, and the model stays loaded. Run `ollama stop {model}` in Terminal before the next run.", file=sys.stderr)
        return ("run", model)
    if policy == "skip":
        _fit_warn(f"{label} {reason}; --fit-policy skip → SKIPPED", indent=indent)
        return ("skip", None)
    if policy == "downshift":
        if rec:
            _fit_info(f"{label} {reason}; --fit-policy downshift → running on {rec} instead")
            return ("run", rec)
        _fit_warn(f"{label} {reason}, and no smaller model fits; --fit-policy downshift → SKIPPED", indent=indent)
        return ("skip", None)

    # policy is None → interactive gate. Needs a terminal to answer.
    # The form depends on how many OTHER models currently fit (STD §10.3):
    #   0 fit  → dead-end: free memory / Tutorial / restart
    #   1 fit  → lettered inline: (r)un <model>, (f)ree memory & restart, (Enter) cancel
    #   ≥2 fit → uniform numbered list: 1..N models (largest-first) + Free-memory + Cancel
    # A "retry" that needs the operator to free memory does NOT re-poll in-process — it directs
    # to ais_restart (state change realized by the restart, not a racing live poll). STD §10.5.
    if not sys.stdin.isatty():
        _fit_warn(f"{label} {reason}, and --fit-policy was not set", indent=indent)
        _fit_err("no terminal to confirm — pass --fit-policy {skip,downshift,force} for non-interactive runs")
        sys.exit(1)

    fitting = _fetch_fitting_models(api, exclude=model)

    # Reply helpers shared by both forms (STD §10.5).
    def _reply_run(chosen: str) -> tuple[str, str]:
        print(f"  \u00b7 Running on {chosen}...", file=sys.stderr)
        return ("run", chosen)

    def _reply_free_and_stop() -> None:
        print('  \u00b7 Close the apps you don\'t need, then run: ais_restart in Terminal '
              '(Cmd+Space \u2192 "Terminal") before choosing a model.', file=sys.stderr)
        _fit_err("Stopped — no benchmark run.")
        sys.exit(1)

    def _reply_cancel() -> None:
        _fit_err("Stopped — no benchmark run.")
        sys.exit(1)

    # 0 fit → dead-end.
    if not fitting:
        _fit_warn(f"{label} {reason}", indent=indent)
        _fit_err("No model fits this machine right now")
        print("  \u00b7 Free memory (close other apps), or see the Tutorial (Module 2.5) for options.", file=sys.stderr)
        print("  \u00b7 Then restart: ais_start", file=sys.stderr)
        sys.exit(1)

    _fit_warn(f"{label} {reason}", indent=indent)

    # 1 fit → lettered inline (STD §10.3-A).
    if len(fitting) == 1:
        only = fitting[0]
        gb = f" (~{only['gb']:.0f} GB)" if only["gb"] else ""
        reprompted = False
        while True:
            print(f"  (r)un {only['id']}{gb}, (f)ree memory & restart, (Enter) cancel \u276f ",
                  file=sys.stderr, end="", flush=True)
            try:
                ans = input().strip().lower()
            except EOFError:
                ans = ""
            if ans == "r":
                return _reply_run(only["id"])
            if ans == "f":
                _reply_free_and_stop()
            if ans == "":
                _reply_cancel()
            if not reprompted:
                print("  \u00b7 didn't catch that — enter r, f, or press Enter to cancel", file=sys.stderr)
                reprompted = True
                continue
            _reply_cancel()

    # ≥2 fit → uniform numbered list (STD §10.3-D).
    n = len(fitting)
    free_idx = n + 1   # "Free memory & restart"
    cancel_idx = n + 2  # "Cancel"
    total = n + 2
    reprompted = False
    while True:
        print(f"  Choose an option [1-{total}], or (Enter) to cancel:", file=sys.stderr)
        for i, m in enumerate(fitting, start=1):
            gb = f"(~{m['gb']:.0f} GB)" if m["gb"] else ""
            print(f"    {i}. {m['id']:<14} {gb:<10} run on this", file=sys.stderr)
        print(f"    {free_idx}. Free memory & restart", file=sys.stderr)
        print(f"    {cancel_idx}. Cancel", file=sys.stderr)
        # flush: stderr is block-buffered once redirected, and an unflushed prompt makes the run
        # look hung. Indent matches the "Choose an option" line above.
        print("  Your choice \u276f ", file=sys.stderr, end="", flush=True)
        try:
            ans = input().strip()
        except EOFError:
            ans = ""
        if ans == "":
            _reply_cancel()
        if ans.isdigit():
            choice = int(ans)
            if 1 <= choice <= n:
                return _reply_run(fitting[choice - 1]["id"])
            if choice == free_idx:
                _reply_free_and_stop()
            if choice == cancel_idx:
                _reply_cancel()
        if not reprompted:
            print(f"  \u00b7 didn't catch that — enter 1-{total}, or press Enter to cancel", file=sys.stderr)
            reprompted = True
            continue
        _reply_cancel()


def _backend_num_ctx(api: str) -> int | None:
    """The context window the BACKEND actually loaded, from /config (AIStudio_1058).

    Read from the server, never from the client's own environment: an exported
    AISTUDIO_NUM_CTX after ais_start does nothing, so the client view can differ
    from what is running. None means unknown, never a guess.
    """
    try:
        import json as _json
        import urllib.request

        with urllib.request.urlopen(f"{api}/config", timeout=5) as resp:
            return _json.loads(resp.read()).get("rag_config", {}).get("num_ctx")
    except Exception:
        return None


def _effective_emulated_gb(explicit: float | None) -> float | None:
    """The emulated size this process should RECORD, which is not always the one it established.

    AIStudio_1061. Under --batch the parent holds the ballast and spawns one child per run. The
    child must record the emulation but must NOT create one — a second mlock of (physical - target)
    on top of the parent's would fail or lock the machine. So the value travels by environment,
    never by argv: argv means "establish this", env means "you are inside this".
    """
    if explicit:
        return explicit
    try:
        env = os.environ.get("AIS_BENCH_EMULATED_GB")
        return float(env) if env else None
    except (TypeError, ValueError):
        return None


def _machine_slug(emulated_gb: float | None) -> str:
    """Filename token identifying the machine, e.g. m4max-128gb or m4max-30gb-emu.

    AIStudio_1059. Public-safe by construction: chip model and RAM size only, never a hostname.
    The `-emu` marker is load-bearing — without it an emulated 30GB run is indistinguishable
    from a real 30GB machine, and the two are not the same measurement.
    """
    emulated_gb = _effective_emulated_gb(emulated_gb)
    rec = _machine_record(emulated_gb)
    chip = (rec.get("chip") or "unknown").lower()
    chip = chip.replace("apple ", "").replace(" ", "")
    if emulated_gb:
        return f"{chip}-{emulated_gb:g}gb-emu"
    return f"{chip}-{rec.get('ram_gb') or '?'}gb"


def _machine_record(emulated_gb: float | None) -> dict:
    """Chip, physical RAM, and any emulated target — so a report identifies its own machine.

    AIStudio_1058: two 27b runs on the same box at different ballast were indistinguishable
    from their artifacts, and the machine had to be recalled rather than read.
    """
    emulated_gb = _effective_emulated_gb(emulated_gb)
    def _sysctl(key: str) -> str | None:
        try:
            return subprocess.run(["sysctl", "-n", key], capture_output=True,
                                  text=True, check=True).stdout.strip()
        except (subprocess.CalledProcessError, FileNotFoundError):
            return None

    chip = _sysctl("machdep.cpu.brand_string")
    memsize = _sysctl("hw.memsize")
    ram_bytes = int(memsize) if memsize and memsize.isdigit() else None
    return {
        "chip": chip,
        "ram_bytes": ram_bytes,
        "ram_gb": round(ram_bytes / 1024**3) if ram_bytes else None,
        "emulated_ram_gb": emulated_gb,
    }


def _validate_args(args) -> None:
    """Reject implausible or contradictory arguments AT PARSE TIME, before anything runs.

    AIStudio_1050 — every one of these was previously accepted and silently applied: --mem-floor-pct
    150 (always true, so the model reloads before every question), --mem-floor-pct -10 (never true,
    silently disabling the mitigation), --top-k 0, --temperature 5.0, and --canonical --model X
    (which discarded the model and ran the pinned one anyway, so a user could believe they had
    benchmarked a model they never ran). Arithmetically valid, obviously wrong, no complaint.
    Validate at the point of derivation, not three steps downstream.
    """
    errs: list[str] = []

    _floor_val = getattr(args, "mem_floor_pct", None)
    if _floor_val is not None and not (0 < _floor_val < 100):
        errs.append(
            f"--mem-floor-pct {_floor_val:g} is not a usable free-memory percentage. "
            "Above 100 reloads before every question; 0 or below never fires at all. Use 1-99 "
            "(default 35)."
        )
    if getattr(args, "top_k", None) is not None and args.top_k < 1:
        errs.append(f"--top-k {args.top_k} would retrieve nothing. Use 1 or more (typically 5-10).")
    if getattr(args, "temperature", None) is not None and not (0.0 <= args.temperature <= 2.0):
        errs.append(f"--temperature {args.temperature:g} is outside the supported 0.0-2.0 range.")

    # Conflicting verbs: --canonical pins its models by definition, so an explicit --model is either
    # a misunderstanding or a reproducibility break. Say which, rather than quietly ignoring it.
    # NB the dest names are counter-intuitive: --canonical -> canonical_exact, --batch -> canonical.
    _exact = getattr(args, "canonical_exact", False)   # --canonical (pinned models)
    _batch = getattr(args, "canonical", False)         # --batch (machine-adaptive)
    _canon = _exact or _batch
    if _exact and _batch:
        errs.append(
            "--canonical and --batch are different verbs: --canonical reproduces the pinned runs, "
            "--batch adapts them to this machine. Choose one."
        )
    if _exact and getattr(args, "model", None):
        errs.append(
            f"--canonical runs each entry on its PINNED model, so --model {args.model} would be "
            "ignored and the reported numbers would not be the model you asked for. Use "
            f"`--batch --model {args.model}` to run the same sets on that model instead."
        )

    if errs:
        # Banner first: every other path opens with it, and an error that arrives without one looks
        # like output from a different program. Sub-details at 2 spaces per CLI Output STD.
        print(f"\033[1m[{SCRIPT_LABEL}]\033[0m", file=sys.stderr)
        print("❌ Invalid arguments — nothing was run.", file=sys.stderr)
        for e in errs:
            print(f"  · {e}", file=sys.stderr)
        raise SystemExit(2)


def main() -> None:
    args = parse_args()
    if args.corpus is not None and not str(args.corpus).strip():
        # An empty --corpus silently fell through to `demo` while PRINTING a blank corpus name —
        # a different corpus than the one asked for, with no signal. AIStudio_1050.
        print(f"\033[1m[{SCRIPT_LABEL}]\033[0m", file=sys.stderr)
        print("❌ --corpus was given but empty — nothing was run.", file=sys.stderr)
        print("  · Name a corpus, or omit the flag to use the default.", file=sys.stderr)
        raise SystemExit(2)
    _validate_args(args)

    # AIStudio_1058 — establish the memory ballast BEFORE any preflight, so every fit check,
    # model load and question in this run sees the emulated machine rather than the real one.
    # atexit (not try/finally) because main() has many exit paths; wired memory must never
    # outlive the process that asked for it.
    if getattr(args, "emulate_ram", None) is not None and not os.environ.get("AIS_BENCH_CHILD"):
        try:
            _ballast = _mem_ballast.lock_to_target(args.emulate_ram)
        except _mem_ballast.BallastError as exc:
            print(f"\033[1m[{SCRIPT_LABEL}]\033[0m", file=sys.stderr)
            print(f"❌ --emulate-ram {args.emulate_ram:g}: {exc}", file=sys.stderr)
            raise SystemExit(2) from exc
        if _ballast is not None:
            _atexit.register(_ballast.release)

    # Child runs spawned by run_canonical suppress their own header (the parent
    # already printed one + the ▶ banner IDs each run); see AIS_BENCH_CHILD below.
    if not os.environ.get("AIS_BENCH_CHILD"):
        print(f"\033[1m[{SCRIPT_LABEL}]\033[0m")

    # --- Preflight opens HERE, unconditionally. It used to live inside _resolve_fit_policy(),
    # which only runs when --model is given — so `ais_bench --corpus nonexistent` skipped every
    # check and happily benchmarked 8 default questions against a corpus that does not exist.
    _is_batch = (getattr(args, "canonical", False) or getattr(args, "canonical_exact", False)
                 or getattr(args, "canonical_id", None) is not None)
    if not _is_batch and not os.environ.get("AIS_BENCH_CHILD"):
        _sep("Preflight")
        _preflight_corpus(getattr(args, "corpus", None) or "demo")

    # AIStudio_931 — canonical/batch mode short-circuits the single-run path.
    # A2 (2026-07-05): --batch-id alone must also trigger it. --batch-id sets
    # `canonical_id` (a different dest than --batch's `canonical`), so `ais_bench
    # --batch-id D` without --batch used to fall through to a single run on the
    # DEFAULT corpus (demo) — a silent-wrong-result trap. Trigger on either.
    if (getattr(args, "canonical", False) or getattr(args, "canonical_exact", False)
            or getattr(args, "canonical_id", None) is not None):
        raise SystemExit(run_canonical(args))

    # AIStudio_1012: --dry-run only previews a --batch run set. Without --batch there is nothing to
    # preview, and silently executing a single run would defeat the flag — stop with a notice instead.
    if getattr(args, "dry_run", False):
        # A single run is previewable too — there was no reason to refuse. Print the resolved job the
        # way --batch previews its set, then exit without touching the model or writing a report.
        _sep("Dry Run")
        print("• Would run ONE job. Add --batch or --canonical to preview a multi-run set, or see")
        print("  --help for the full set of options.")
        print(f"  · Corpus         : {getattr(args, 'corpus', 'demo')}")
        print(f"  · Model          : {getattr(args, 'model', None) or 'API default'}")
        print(f"  · Questions      : {getattr(args, 'questions', None) or 'corpus default set'}")
        # args.top_k / args.temperature are None until the corpus defaults are read at run time.
        # Printing the raw None misreports the preview — say where the value will come from instead.
        _tk = getattr(args, "top_k", None) if getattr(args, "top_k", None) is not None else "corpus default (10 for the financial corpora, else 5)"
        _tp = getattr(args, "temperature", None) if getattr(args, "temperature", None) is not None else "corpus default (0.3)"
        print(f"  · Top K          : {_tk}")
        print(f"  · Temperature    : {_tp}")
        _need_preview = _model_need_gb(getattr(args, "api", "http://localhost:8000"), getattr(args, "model", None))
        _thr_preview = (f"below the {_need_preview:.1f} GB this model needs" if _need_preview
                        else "below what this model needs")
        _clean = ("no — resident models left as they are (--no-ollama-restart)" if getattr(args, "no_ollama_restart", False)
                  else f"yes — clear resident models first, and reload the model mid-run if free memory falls {_thr_preview}")
        print(f"  · Clean baseline : {_clean}")
        print("• Nothing was run and no report was written.")
        return

    # ── Scope (AIStudio_882): load + validate the firm-universe up front ─────────
    # --scope names a firm subset; the resolver hard-errors on a missing named scope
    # (never a silent fallback). We surface the firm-token universe here. Applying it as
    # a retrieval source_path restriction is the paired sub-step (the --scope ↔ /ask
    # firm-allowlist mechanism, deferred per design #3). --scope does NOT filter questions.
    scope_firms: list[str] = []
    scope_tokens: list[str] = []
    if args.scope:
        _stem = args.scope
        if _stem.startswith(args.corpus + "_"):
            _stem = _stem[len(args.corpus) + 1:]  # tolerate a corpus-prefixed stem
        try:
            _rows = _scope.load_entities(args.corpus, _stem)
        except _scope.ScopeError as e:
            print(f"❌ --scope {args.scope!r} could not be resolved:\n{e}")
            sys.exit(2)
        scope_firms = [n for n in (_scope.entity_name(r) for r in _rows) if n]
        scope_tokens = [f.replace(" ", "_") for f in scope_firms]
        print(f"• scope {args.scope} → {len(scope_firms)} firm(s): {', '.join(scope_firms)}")
        # AIStudio_882 (scope application): scope_tokens ride the /ask `allowed_source_paths`
        # field — the server ANDs them with each question's entity logic (intersect). An
        # out-of-scope question retrieves nothing; a scope-only run retrieves across the scope.

    # ── Fetch corpus metadata defaults ───────────────────────────────────────
    # Apply corpus metadata defaults for params not explicitly set via CLI.
    # CLI flag → corpus metadata default → hardcoded fallback.
    try:
        import urllib.request
        info_url = f"{args.api}/corpus/{args.corpus}/info"
        with urllib.request.urlopen(info_url, timeout=5) as resp:
            _info = __import__("json").loads(resp.read())
        _corpus_top_k = _info.get("default_top_k")
        _corpus_temp  = _info.get("default_temperature")
        _corpus_alpha = _info.get("default_hybrid_alpha")
        _corpus_min   = _info.get("default_min_score")
    except Exception:
        _corpus_top_k = _corpus_temp = _corpus_alpha = _corpus_min = None

    if args.top_k is None:
        args.top_k = _corpus_top_k if _corpus_top_k is not None else 5
    if args.temperature is None:
        args.temperature = _corpus_temp if _corpus_temp is not None else 0.3
    if args.alpha is None and _corpus_alpha is not None:
        args.alpha = _corpus_alpha
    if args.min_score is None and _corpus_min is not None:
        args.min_score = _corpus_min

    # AIStudio_1020: memory-fit gate for this single run. Only when an explicit --model was given
    # (a default-model run is backstopped by the API's own /ask preflight). May skip the run or
    # downshift args.model to a model that fits. Emits its own `--- Preflight` bundle (CLI Output §2).
    # AIStudio_1037 — clear FIRST, then judge fit. Running this after the fit check meant bench
    # exempted an already-resident model ('does not need room to load again') and then unloaded
    # that very model, so the question arrived with the model gone and too little free memory —
    # blocked by a state bench had itself created one step earlier. Start from a known baseline. Default ON: a sweep that inherits a resident
    # model is measuring the previous run, not this one. This is a preflight check, not run output.
    if not args.no_ollama_restart:
        print("▶ Clearing resident models for a clean memory baseline...")
        # Clear EVERYTHING, including the model about to be benchmarked. Excluding the target (as
        # this did until v2.25.2) meant the baseline was not clean at all: the run inherited that
        # model's memory from whatever ran before, and the step reported "already clean" while the
        # model sat resident holding 8.6 GB. The reload costs one model load on question 1, which is
        # exactly what a baseline measurement should include.
        _stopped = _ollama_stop_all()
        if _stopped:
            print(f"  ✅ Cleared {len(_stopped)}: {', '.join(_stopped)}")
            print("  · Question 1 therefore includes model-load time. Skip with --no-ollama-restart.")
        else:
            print("  ✅ Already clean — no resident models to clear.")

    if args.model:
        # (No separator print here: Preflight is now one unified section opened in main(), so the
        #  blank line this used to emit orphaned itself in the middle of the checks.)
        _fit_action, _fit_model = _resolve_fit_policy(args.api, args.model, args.fit_policy)
        if _fit_action == "skip":
            return  # skip reason already printed under --- Preflight by _resolve_fit_policy
        args.model = _fit_model

    # Resolve paths — output to benchmarks/{corpus}/reports/ with timestamp.
    # The directory is created only once there are results to write. Creating it up front left a
    # stray benchmarks/<corpus>/reports/ tree behind for corpora that do not exist (observed
    # 2026-07-18: `--corpus nonexistent_corpus` produced a real folder before the run was rejected),
    # which then looks like evidence a corpus was benchmarked when it never was.
    script_dir = Path(__file__).parent
    reports_dir = script_dir / args.corpus / "reports"
    # STD - General - Naming Conventions: time component is HHMM (no hyphen)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H%M")

    # Model slug for filename — shorten to filesystem-safe form
    # e.g. "gemma3:27b" → "gemma3-27b", "llama3.1:8b" → "llama3.1-8b", None → "default"
    _model_raw = args.model or "default"
    _model_slug = _model_raw.replace(":", "-").replace("/", "-")[:20]

    # Build filter suffix for filename so scope/lang/ablation runs are distinguishable
    # Descriptor ordering: LEAST-VOLATILE FIRST (Naming STD §2). Fields that rarely
    # change for a corpus lead; the dial you sweep most (top_k) sits last, just before
    # the timestamp. Order: questions → scope → question sub-selectors → ablations → top_k.
    filter_parts = []
    # questions: the named set/stem (the default set is unlabelled, so a baseline run
    # stays clean and a non-default set self-identifies in the filename).
    if args.questions and "/" not in str(args.questions) and "\\" not in str(args.questions):
        _q_stem = str(args.questions).strip().lower().replace(" ", "_")[:24]
        filter_parts.append(_q_stem)
    if args.scope:
        filter_parts.append(args.scope)
    if args.topics:
        first_topic = args.topics.split(",")[0].strip().lower().replace(" ", "_").replace("&", "and")[:20]
        filter_parts.append(f"topics_{first_topic}")
    if args.question_ids:
        filter_parts.append("qids")
    if args.lang_questions:
        filter_parts.append("langq_" + "_".join(sorted(args.lang_questions)))
    # Ablation markers — keep entity/keyword-ablated runs distinguishable in report names
    if args.entity_filter_mode != "auto":
        filter_parts.append(f"ef-{args.entity_filter_mode}")
    if args.keywords == "off":
        filter_parts.append("kwoff")
    # Top-K descriptor (Naming STD §14: fields that describe the report). Most-swept dial
    # → last before the timestamp. Makes runs differing only by K distinguishable.
    filter_parts.append(f"top_k{args.top_k}")
    filter_suffix = ("_" + "_".join(filter_parts)) if filter_parts else ""

    # Naming STD §2: datetime is ALWAYS the last field, after all descriptors.
    # base_name = benchmark_{corpus}_{model}_{descriptors}_{timestamp}
    # AIStudio_1059 — the machine is part of the identity of a run, not metadata about it.
    _mach_slug = _machine_slug(getattr(args, "emulate_ram", None))
    base_name = f"benchmark_{args.corpus}_{_model_slug}_{_mach_slug}{filter_suffix}_{timestamp}"
    reports_dir.mkdir(parents=True, exist_ok=True)
    output_path = reports_dir / f"{base_name}.json"
    questions_path = args.questions

    # Preflight header printed by ais_bench.sh shell wrapper

    questions = load_questions(questions_path, corpus=args.corpus)
    questions_label = (
        str(questions_path)
        if questions_path
        else f"benchmarks/{args.corpus}/{args.corpus}_questions.yaml"
    )
    questions_sha = _file_sha8(questions_label)
    total_loaded = len(questions)

    # Apply filters
    if args.topics or args.question_ids or args.lang_questions:
        questions, applied_filters = filter_questions(
            questions,
            topics=args.topics,
            question_ids=args.question_ids,
            lang_questions=args.lang_questions,
        )
        if not questions:
            print(f"❌ No questions matched filters: {', '.join(applied_filters)}")
            print(f"   Loaded {total_loaded} from {questions_label}, filtered to 0.")
            return
        print("▶ Checking questions...")
        for _n in _QUESTIONS_NOTE:
            print(f"  · {_n}")
        print(f"  ✅ {len(questions)} of {total_loaded} loaded after filters.")
        _q_filter_note = f"{questions_label} ({', '.join(applied_filters)})"
    else:
        print("▶ Checking questions...")
        for _n in _QUESTIONS_NOTE:
            print(f"  · {_n}")
        print(f"  ✅ {len(questions)} loaded.")
        _q_filter_note = str(questions_label)

    model_label = args.model if args.model else "API default (llama3.1:8b)"
    # --- Input Parameters (after Preflight: only worth printing for a run that will happen)
    _sep("Input Parameters")
    _params: list[tuple[str, str]] = [
        ("Questions", _q_filter_note),
        ("Corpus", str(args.corpus)),
        ("Model", model_label),
        ("Top K", str(args.top_k)),
        ("Temperature", str(args.temperature)),
    ]
    if args.alpha is not None:
        _params.append(("Alpha", str(args.alpha)))
    if args.min_score is not None:
        _params.append(("Min Score", str(args.min_score)))
    if args.scope:
        _params.append(("Scope", f"{args.scope} ({len(scope_firms)} firms)"))
    _params += [
        ("Query-expansion", "on" if args.query_expansion else "off"),
        ("Entity-filter", str(args.entity_filter_mode)),
        ("Keywords", str(args.keywords)),
    ]
    # Timeout is a run parameter like any other — it was only visible in the batch preview line,
    # so a single run never showed the value it was actually using.
    if getattr(args, "timeout", None) is not None:
        _params.append(("Timeout", f"{args.timeout:g}s"))
    _w = max(len(k) for k, _ in _params)
    for _k, _v in _params:
        print(f"• {_k.ljust(_w)} : {_v}")

    # --- Firm override message
    if args.firm:
        print(f"• --firm '{args.firm}' active — applied to all queries (overriding YAML firm fields)")

    # --- Running
    _sep("Running")

    results = []
    _reloads = 0
    for i, q in enumerate(questions, 1):
        corpus = q.get("corpus") or args.corpus
        # CLI --firm overrides per-question firm field; otherwise use YAML's firm
        effective_firm = args.firm if args.firm else q.get("firm")
        print(f"▶ [{i}/{len(questions)}] {q['description']}...")
        _mem_before = _free_memory_gb()  # AIStudio_1037 / _1059 — GB, not percent

        # AIStudio_1037 — recycle before the guard has to block. Per-question working memory is not
        # fully returned, so on a constrained machine free memory slides until the remaining questions
        # are refused. Reloading costs ~10s once; losing the tail of the run costs the run. Announce
        # it, because an unexplained pause reads as a hang.
        # Trigger on headroom relative to THIS model, not a fixed percentage. A 35% floor is about
        # right for a 6GB model on 24GB, needlessly eager for a 4GB one, and fires too late for an
        # 11GB one — the question is always "does this model still fit?", which depends on its size.
        # --mem-floor-pct remains an absolute backstop for the case where the size is unknown.
        # Only consider recycling if the model is NOT already resident. A loaded model does not need
        # room to load into, and recycling one that is working fine costs a full reload for nothing.
        # Residency exempts a model from being REFUSED (it needs no room to load again). It must not
        # exempt it from being RECYCLED: a resident model is the only kind that can have accumulated
        # per-question memory, so skipping the recycle for it disabled the mitigation entirely —
        # observed live, 7 of 8 questions blocked at a flat 27% while the model sat loaded.
        # AIStudio_1059 — the threshold is the model's own footprint in GB. --mem-floor-pct is
        # the fallback for the UNKNOWN-size case only; it no longer wins a max() against the
        # size-derived figure, which is what made a 6GB-model-on-24GB default fire on every
        # question of a 12b run that answered fine at every reading.
        _need_gb = _model_need_gb(args.api, args.model)
        if _need_gb is None:
            _total = _total_ram_gb()
            _need_gb = (args.mem_floor_pct / 100.0 * _total) if _total else None
        if (not args.no_ollama_restart and _mem_before is not None and _need_gb is not None
                and _mem_before < _need_gb and i > 1):
            print(f"  ⚠ memory {_mem_before:.1f} GB free, below the {_need_gb:.1f} GB "
                  f"{args.model or 'this model'} needs — reclaiming memory by swapping the model out and in...")
            _reload_t0 = time.monotonic()
            _ollama_stop_all()
            _reloads += 1
            # `ollama stop` returns as soon as the request is ACCEPTED — the unload completes
            # asynchronously a moment later. Measuring immediately reported the pre-unload figure, so
            # the guard then blocked the very question the reload was performed for, and memory was
            # observed jumping +23 points DURING that blocked question. Poll until it actually
            # recovers. Waiting here is the whole point: it converts a lost question into a slow one.
            _recovered = _mem_before
            for _ in range(60):                      # up to ~30s: giving up early costs a question,
                                                     # waiting costs seconds
                time.sleep(0.5)
                _now = _free_memory_gb()             # AIStudio_1059 — GB, matching _recovered
                if _now is not None and _now > _recovered:
                    _recovered = _now
                if _need_gb is not None and _recovered >= _need_gb:
                    break
            _reload_sec = time.monotonic() - _reload_t0
            if _recovered is not None and _recovered > _mem_before:
                # AIStudio_1062 — state the COST, not just the intent. v2.28.3 announced a reload
                # "tens of seconds for a large model" and then never said what it actually took.
                print(f"  🟢 memory {_mem_before:.1f} → {_recovered:.1f} GB free "
                      f"(model reloaded, {_reload_sec:.1f}s)")
                _mem_before = _recovered
            else:
                # Say so plainly rather than claiming success: if the memory is not held by the model
                # process, reloading it is aimed at the wrong target and the user needs to know.
                print(f"  ⚠ reload did not free memory (still {_recovered:.1f} GB after {_reload_sec:.1f}s) — "
                      f"the accumulated memory may not be held by the model. This question will likely be blocked.")

        # AIStudio_875: --query-expansion and --entity-filter map directly to server request
        # fields. --entity-filter yaml forwards the question's entity_filter; none/auto leave it
        # to the server (auto self-populates from detected entities). hybrid_alpha enables the
        # hybrid path the server expansion uses.
        # v2.4.0: --keywords off suppresses the (independent) BM25 keyword channel — the
        # keyword-channel ablation (old no_keyword_hint).
        _q_ef = q.get("entity_filter") or None
        _q_kw = (q.get("keywords") or None) if args.keywords == "on" else None
        _mode = args.entity_filter_mode
        # yaml → hand-feed the question's entity_filter; none/auto → server decides (auto self-populates)
        _eff_ef = _q_ef if _mode == "yaml" else None
        _eff_alpha = args.alpha if args.alpha is not None else 0.5  # hybrid on so expansion/BM25 fire

        result = run_query(
            api=args.api,
            query=q.get("query") or q.get("question", ""),
            corpus=corpus,
            top_k=args.top_k,
            temperature=args.temperature,
            model=args.model,
            firm=effective_firm,
            year=q.get("year"),
            hybrid_alpha=_eff_alpha,
            min_score=args.min_score,
            entity_filter=_eff_ef,
            allowed_source_paths=scope_tokens or None,
            keywords=_q_kw,
            query_expansion=args.query_expansion,
            entity_filter_mode=_mode,
            timeout=args.timeout,
        )

        ev = evaluate(result, q.get("expected_keywords", []) or q.get("keywords", []),
                      entity_filter=_eff_ef)

        # AIStudio_1014: a RED with zero citations but a substantive, GROUNDED answer is an
        # attribution failure, not a content failure. Re-rate it AMBER and say which it is — the
        # published numbers should not call "forgot to cite" the same thing as "made it up".
        _ctx = ((result.get("data") or {}).get("context")) if result.get("ok") else None
        _g = _groundedness((result.get("data") or {}).get("answer", "") if result.get("ok") else "", _ctx)
        ev["groundedness"] = _g
        if ev.get("rating") == "RED" and ev.get("citation_count") == 0 and _g is not None:
            if _g >= 0.70:
                ev["rating"] = "AMBER"
                ev["uncited_but_grounded"] = True
                ev["reason"] = f"Answer is grounded in the retrieved context ({_g:.0%} lexical overlap) but emitted no citations."
            elif _g < 0.40:
                ev["ungrounded"] = True
                ev["reason"] = f"Answer shows little overlap with the retrieved context ({_g:.0%}) — possible fabrication."
        status = {"GREEN": "🟢", "AMBER": "🟡", "RED": "🔴", "BLOCKED": "🔲"}.get(ev.get("rating"), "✅" if ev["pass"] else "❌")
        _lang = q.get("language", "en")
        _lang_marker = " (*)" if _lang and _lang != "en" else ""
        _missing_str = f" | missing: {', '.join(ev['missing_keywords'])}" if ev.get("missing_keywords") else ""
        _density_str = f" | density: {ev['citation_density']}⚠" if ev.get("low_citation_density") else ""
        if ev.get("uncited_but_grounded"):
            _density_str += f" | grounded {ev['groundedness']:.0%}, uncited"
        elif ev.get("ungrounded"):
            _density_str += f" | ⚠ only {ev['groundedness']:.0%} grounded"
        # AIStudio_1037: memory at question boundaries — the curve that reveals sweep starvation.
        _mem_after = _free_memory_gb()
        _mem_str = ""
        if not getattr(args, "mem_track", True):
            _mem_before = _mem_before  # still recorded to JSON, just not displayed
        elif _mem_before is not None and _mem_after is not None:
            _arrow = "→" if _mem_after != _mem_before else "="
            _mem_str = f" | mem {_mem_before:.1f} {_arrow} {_mem_after:.1f} GB free"
        elif getattr(args, "mem_track", True) and _mem_after is not None:
            _mem_str = f" | mem {_mem_after:.1f} GB free"
        print(
            f"  {status} {result['elapsed_sec']}s | {ev['citation_count']} citation(s){_missing_str}{_density_str}{_lang_marker}{_mem_str}"
        )

        # AIStudio_841: --verbose and --super-verbose output
        _verbose = getattr(args, 'verbose', False) or getattr(args, 'super_verbose', False)
        _super = getattr(args, 'super_verbose', False)
        if _verbose and result["ok"]:
            _data = result["data"]
            _ef = _eff_ef or []  # AIStudio_867: show what was actually sent, not the YAML value
            _chunks = _data.get("chunks_retrieved", "?")
            _first_src = ""
            if (_data.get("citations") or []):
                _first_src = (_data["citations"][0].get("source") or "").split("/")[-1]
            _diff = q.get("difficulty") or ""
            _aloc = q.get("answer_location") or ""
            _meta = f" | difficulty: {_diff}" if _diff else ""
            _meta += f" | answer_loc: {_aloc}" if _aloc else ""
            print(f"    · chunks_retrieved: {_chunks} | entity_filter: {_ef or 'none'} | first_source: {_first_src or 'none'}{_meta}")
        if _super and result["ok"]:
            _data = result["data"]
            _rq = _data.get("retrieval_query") or q.get("query", "")
            _model = _data.get("model_used", "?")
            _kw = _q_kw or []   # effective sent keywords (always forwarded)
            _ef = _eff_ef or []   # AIStudio_867: effective sent entity_filter
            print(f"    · original_query:   {q.get('query', '')[:100]}")
            print(f"    · retrieval_query:  {_rq[:100]}")
            print(f"    · entity_tokens:    {_ef}")
            print(f"    · keywords_sent:    {_kw}")
            print(f"    · model_used:       {_model}")
            _ans = (_data.get("answer") or "").strip()
            print(f"    · answer:           {_ans[:200]}{'...' if len(_ans) > 200 else ''}")

        # AIStudio_1039: keep the retrieved context in the artifact — it is the only thing that makes
        # a RED-uncited answer auditable after the fact (grounded-but-untagged vs fabricated).
        results.append({"question": q, "result": result, "eval": ev,
                        "memory": {"free_gb_before": _mem_before,  # AIStudio_1059 — GB, not percent
                                   "free_gb_after": _mem_after,
                                   "need_gb": _need_gb}})

    # Summary
    passed = sum(1 for r in results if r["eval"]["pass"])
    total = len(results)
    # AIStudio_1038: a BLOCKED question never ran, so its ~0.02s must not drag the average — that
    # is how "avg latency 6.6s" happened on a run where the one real question took 66s.
    _timed = [r for r in results if r["result"]["ok"] and r["eval"].get("rating") != "BLOCKED"]
    avg_latency = sum(r["result"]["elapsed_sec"] for r in _timed) / max(1, len(_timed))

    _sep("Summary")
    _greens = sum(1 for r in results if r["eval"].get("rating") == "GREEN")
    _ambers = sum(1 for r in results if r["eval"].get("rating") == "AMBER")
    _reds = sum(1 for r in results if r["eval"].get("rating") == "RED")
    _blocked = sum(1 for r in results if r["eval"].get("rating") == "BLOCKED")
    _scored = total - _blocked
    _blk_str = f"  ⚫ {_blocked}" if _blocked else ""
    print(f"• {passed}/{_scored} passed (binary test) | 🟢 {_greens}  🟡 {_ambers}  🔴 {_reds}{_blk_str} | avg latency: {round(avg_latency, 1)}s")
    if _blocked:
        # Say it plainly: these were never asked, so they are excluded from the denominator.
        print(f"• {_blocked} question(s) BLOCKED by the fit guard — not scored, excluded from the pass rate.")
        print("  ❌ The model did not run on these. Free memory (`ollama stop <model>`) or use a smaller model, then re-run.")

    # AIStudio_1037: sweep memory drift — the headline diagnostic for self-starvation.
    # A sweep should hold memory roughly constant; a monotonic slide means per-question working
    # memory (KV cache / retrieval context) is not being released, and on a constrained box the
    # /ask fit guard will start BLOCKing the tail of the run (0.02s + 0 citations).
    # The FIRST question's drop is dominated by loading the model into memory (a one-time cost,
    # e.g. ~5 points for an 8B on 128GB), which is NOT accumulation. Report it separately and
    # measure drift from the post-load steady state (after Q1) so the warning tracks the real
    # signal — memory that keeps sliding once the model is already resident.
    _mem_pts = [(r.get("memory") or {}).get("free_pct_after") for r in results]
    _mem_pts = [m for m in _mem_pts if m is not None]
    _mem_pre = (results[0].get("memory") or {}).get("free_pct_before") if results else None
    if _mem_pts:
        _mem_end = _mem_pts[-1]
        _load_cost = (_mem_pre - _mem_pts[0]) if _mem_pre is not None else None
        _steady = _mem_pts[0]
        _drift = _mem_end - _steady          # post-load drift — the accumulation signal
        _n_after = max(len(_mem_pts) - 1, 0)  # questions measured after the load
        _flag = ""
        _need_end = _model_need_gb(args.api, args.model)
        if _n_after >= 2 and _drift <= -(0.1 * (_steady or 1)):
            _flag = "  ⚠ memory keeps sliding after load — suspect sweep accumulation (AIStudio_1037)"
        elif _need_end and _mem_end <= _need_end:
            # AIStudio_1059 — only warn about blocks when memory is actually below what the
            # model needs. The old form keyed off a fixed 25% and fired on a run with zero blocks.
            _flag = f"  ⚠ ended below the {_need_end:.1f} GB this model needs — later questions may have been blocked"
        _load_str = f"load {_load_cost:+.1f} GB · " if _load_cost is not None else ""
        # The LOWEST point matters more than the end value: a transient dip is what actually trips
        # the fit guard mid-sweep, and it can recover before the run finishes.
        _low = min(_mem_pts)
        _low_str = f" · low {_low:.1f} GB" if _low < _steady else ""
        print(
            f"• memory: {_load_str}steady {_steady:.1f} GB → {_mem_end:.1f} GB free at end{_low_str} "
            f"({_drift:+.1f} GB over {_n_after} question(s) after load){_flag}"
        )
    for r in results:
        status = {"GREEN": "🟢", "AMBER": "🟡", "RED": "🔴", "BLOCKED": "🔲"}.get(r["eval"].get("rating"), "✅" if r["eval"]["pass"] else "❌")
        _lang = r["question"].get("language", "en")
        _lang_marker = " (*)" if _lang and _lang != "en" else ""
        print(f"  {status} {r['question']['id']}{_lang_marker}")
        if r["eval"].get("no_info_signal"):
            print(
                f"  ⚠ {r['question']['id']}: model said 'no information' — possible retrieval miss."
            )
        if r["eval"].get("low_citation_density"):
            print(
                f"  ⚠ {r['question']['id']}: low citation density ({r['eval']['citation_density']}) — correct answer, sparse attribution."
            )
        if r["eval"].get("entity_coverage") is not None and r["eval"]["entity_coverage"] < 1.0:
            missing_e = r["eval"].get("entities_missing", [])
            print(
                f"  ⚠ {r['question']['id']}: entity coverage {r['eval']['entity_coverage']} — uncited: {', '.join(missing_e)}"
            )

    # Write JSON results
    with open(output_path, "w") as f:
        json.dump(
            {
                "run_at": datetime.now().isoformat(),
                "config": {
                    "corpus": args.corpus,
                    "scope": args.scope,
                    "scope_firms": scope_firms,
                    "top_k": args.top_k,
                    "temperature": args.temperature,
                    "alpha": args.alpha,
                    "min_score": args.min_score,
                    "model": args.model,
                    "api": args.api,
                    "questions_file": questions_label,
                    "questions_sha8": questions_sha,
                    "machine": _machine_record(getattr(args, "emulate_ram", None)),
                    "num_ctx": _backend_num_ctx(args.api),
                },
                "summary": {
                    "total": total,
                    "passed": passed,
                    "avg_latency_sec": round(avg_latency, 2),
                },
                "results": results,
            },
            f,
            indent=2,
        )

    # Write markdown
    _wm_kwargs = dict(scope_firms=scope_firms, questions_label=questions_label, questions_sha=questions_sha)
    if not args.no_markdown:
        write_markdown(results, args, output_path, **_wm_kwargs)

    _pdf_note: list[str] = []   # (c) deferred, non-nagging PDF notes — surfaced in --- Reports
    # Write PDF via pandoc (always attempted)
    if args.no_markdown:
        write_markdown(results, args, output_path, **_wm_kwargs)
    md_path = output_path.with_suffix(".md")
    pdf_path = output_path.with_suffix(".pdf")
    html_path = output_path.with_suffix(".html")
    import subprocess

    try:
        r1 = subprocess.run(
            ["pandoc", str(md_path), "-o", str(html_path), "--standalone"],
            capture_output=True,
            text=True,
        )
        if r1.returncode != 0:
            print(f"  ⚠ PDF skipped: pandoc error: {r1.stderr.strip()[:80]}")
        else:
            # Render HTML → PDF in-process. Previously this shelled out to a temp
            # script under sys.executable, which could be a different interpreter than
            # the one bench.py runs in — so a weasyprint installed in bench.py's env
            # still reported "install weasyprint". Importing here uses the SAME env.
            try:
                from weasyprint import HTML

                HTML(filename=str(html_path)).write_pdf(str(pdf_path))
            except ImportError:
                print(
                    "  ⚠ PDF skipped — install weasyprint: pip3 install weasyprint --break-system-packages"
                )
            except Exception as e:
                print(f"  ⚠ PDF skipped — weasyprint error: {str(e)[:80]}")
            finally:
                if html_path.exists():
                    html_path.unlink()
    except FileNotFoundError:
        # (c) The PDF step is optional. Nagging every run for months trained the eye to skip
        # warnings, which is exactly how a real ⚠ gets missed. State it once per run as a
        # neutral sub-detail, not a warning, and only when a PDF was actually wanted.
        _pdf_note.append("⚠ PDF skipped — pandoc not installed: brew install pandoc")

    # Bundle reports as zip for upload + audit workflow (AIStudio_829)
    # zip contains: json + md + pdf (if exists). Copied to ~/Downloads/.
    import zipfile as _zipfile

    downloads = Path.home() / "Downloads"
    downloads.mkdir(exist_ok=True)
    zip_name = f"{base_name}.zip"
    zip_dest = downloads / zip_name

    _files_to_zip = [f for f in [output_path, md_path, pdf_path] if f.exists()]
    with _zipfile.ZipFile(zip_dest, "w", _zipfile.ZIP_DEFLATED) as zf:
        for fpath in _files_to_zip:
            zf.write(fpath, fpath.name)

    _sep("Reports")
    print(f"✅ Reports written to {reports_dir}/")
    print(f"  · {output_path.name}")
    if md_path.exists():
        print(f"  · {md_path.name}")
    if pdf_path.exists():
        print(f"  · {pdf_path.name}")
    print(f"  · Bundled: ~/Downloads/{zip_name} ({len(_files_to_zip)} files)")
    print("  · Open the .md report for the full per-question breakdown and citations.")
    for _n in _pdf_note:
        print(f"  {_n}")


if __name__ == "__main__":
    main()
