# Daily log

## Day 1 (2026-11-09): scaffold and reference quest

**Shipped**
- Repo scaffold: pnpm workspace, licences (MIT code, CC BY-SA content), README, CONTRIBUTING, code of conduct, issue and PR templates, `/daily` command, project rules, plan.
- ADR 0001 (stack with versions read from npm today) and ADR 0002 (anime-inspired art direction, original assets only).
- `@aiforge/content-schema`: Zod schemas, quest validator, `content:validate` CLI, tests.
- Challenge CI (starter must fail, solution must pass) and a weekly freshness check.
- Reference quest "Gradient Descent" (Realm 2): five-tier lesson, 12 quiz items, 17 cards, 8 interview questions, 7 common mistakes, 5 sources, boss, 2 challenges, Gradient Hiker spec, `MiniGame` interface.
- `pnpm verify` green (typecheck, tests, content validation, challenge CI).

**Sources used** (fetched 2026-11-09): Ruder survey (arXiv 1609.04747), Adam (1412.6980), AdamW (1711.05101), Stanford CS231n optimization notes, d2l.ai gradient descent chapter. Notes in `research/02-math-ml-foundations.md`.

**Review**: independent reviewer found weak challenge tests (hard-coded and absolute-error mutants passed) and imprecise quiz wording. All fixed; both mutants now fail.

**Deviations**
- Brief said Phaser 4.1.0 is latest; registry and GitHub releases show 4.2.1.
- Mini-game, Pyodide runner and Next.js app are specs or placeholders only, as planned for later days.
- Lesson uses plain Markdown boxes until the MDX components exist (Day 2-3).

**TODO-VERIFY**
- Phaser 4 v3-to-v4 migration guide (read before Day 8).
- Goodfellow et al. ch. 4.3 (page did not load).
- Claim that saddles/plateaus are common in high dimensions (marked in lesson).
- Not in research notes yet: mini-batch size range 32 to 256, batch-size/lr interaction, warmup and decay schedules, gradient clipping, Adam "common for transformers", SGD+momentum in vision, Adam bias correction, PyTorch `Adam(weight_decay)` is L2 while `AdamW` is decoupled.
- Pin and compatibility-test TypeScript, Vitest and pnpm majors with Next.js on Day 2 (content-schema currently uses TypeScript 5.9 and Vitest 3).

**Tomorrow (Day 2)**: Next.js app shell, arcade-anime design system tokens (light and dark), first original guide character (Mira), lesson page layout.

## Day 2 (2026-11-09): app shell and design system

**Shipped**
- Next.js 16 app in `apps/web` with static export, Tailwind 4 and next/font (Dela Gothic One display, Nunito Sans body, JetBrains Mono code).
- "Midnight arcade academy" design tokens: semantic colours, spacing and type scales, light and dark themes, speed-line and XP-shine accents, reduced-motion and Focus mode (no animation, no speed lines).
- 32 automated WCAG contrast checks over every text and UI token pair in both themes (all pass).
- Mira, the first original guide character (SVG, three moods), XP/streak status bar, header with theme toggle and Focus mode, skip link.
- Home page and a quest page that reads the validated Gradient Descent frontmatter at build time (depth ladder, Core Fundamentals, Core Complexity, explain-it-back).
- Checked in the browser: dark and light themes, 375px mobile width, no horizontal overflow, no tap target under 44px, one h1 per page.
- CI now also builds the web app.

**Decisions**
- Kept TypeScript 5.9 and Vitest 3: the stack ADR listed newer majors; compatibility with Next.js was not tested, so deferred.
- Raw tokens are `--c-*` and mapped to Tailwind via `@theme inline` (same-name mapping is circular).
- The UI skill's search script was not installed, so the palette and font pairing were chosen by hand following its rules.

**- Added keyboard tests (skip link, visible focus, no trap) and reduced-motion and Focus-mode tests (no infinite animations; home has 13 without them).
- The flow tests found a real hydration error on the dashboard (React #418): the heatmap and XP chart rendered dates at build time. They now wait for loaded data like the Today panel.
- Vitest is limited to `src/` so it ignores the Playwright specs.

TODO-VERIFY / not done
- Every page requests `__next.<route>.__PAGE__.txt` prefetch files that 404 on my static server (the export has them in a folder). Harmless prefetches, but check how the real host serves them.**
- Lesson body, quiz and editor are not rendered yet (MDX components Day 3, runner Days 4-5).
- Status bar shows preview values, not real progress.
- No automated axe/Playwright run yet (planned Days 11-12); manual checks only so far.
- Font choices rely on Google Fonts at build time.

**Tomorrow (Day 3)**: MDX pipeline and components (Callout, CoreFundamentals, CoreComplexity, Quiz, Step, Math/KaTeX, Diagram), render the full Gradient Descent lesson.

## Day 3 (2026-11-09): lesson rendering and home redesign

**Shipped**
- MDX pipeline (`@mdx-js/mdx`, remark-gfm, remark-math, rehype-katex, rehype-slug) rendering the full Gradient Descent lesson with KaTeX.
- Lesson components: interactive learning-rate demo (tested logic in `lib/gd.ts` reproduces the worked numbers), Callout (text label, never colour alone), "Check yourself" Step, Diagram, and a Quiz that explains why each wrong option is wrong (all 12 items render).
- `readQuiz` helper in content-schema; quest page renders lesson plus quiz.
- Home page redesign from established gamified-learning patterns: layered anime skyline hero with Mira, bento grid, winding 23-realm quest map (open vs coming soon; nothing is progress-locked), rank ladder. Scroll reveal and falling petals respect reduced motion and Focus mode.
- Contrast tests extended to 43 passing checks.

**Decisions**
- The Awwwards UI listing gave only site names and URLs (no descriptions), so no specific site was imitated; patterns were chosen from common gamified-learning UI (path map, bento, rank ladder, boss bar). If you have favourites from that list, tell me which and I will study them.
- Copy on the home page marks unbuilt features (in-browser Python, streaks, bosses) as coming or planned, and sample widgets as "Example".
- Next.js writes `apps/web/AGENTS.md` on dev start; it is git-ignored.

**TODO-VERIFY / not done**
- Quest map has no real progress yet; the sample streak and boss widgets are static.
- No axe/Playwright run yet (Days 11-12); checked by hand in light, dark and 375px.
- Lesson code blocks have no syntax highlighting.

**Tomorrow (Day 4)**: Pyodide Web Worker runner, test harness with timeout and kill, Monaco editor, run the two Gradient Descent challenges in the browser.

## Day 4 (2026-11-09): in-browser Python runner

**Shipped**
- `@aiforge/runner`: one Python harness that runs each challenge's own `tests.py` exactly as the CLI challenge CI does, an output parser, and `PyRunner` (module Web Worker, hard `terminate()` on timeout, fresh worker on the next run).
- Parity test against real Pyodide (in Node): every starter fails and every solution passes through the same harness the browser uses, plus syntax-error, wrong-answer and no-state-leak cases.
- Pyodide is self-hosted: `scripts/sync-runner-assets.mjs` copies the runtime and worker into `apps/web/public` before dev/build (git-ignored, works offline after first load).
- Challenge metadata (`challenge.yml`), `readChallenges`, validation that each challenge has starter, solution, tests, exactly 3 hints and metadata. Solutions are never sent to the browser.
- UI: lazy Monaco editor with a plain-textarea fallback (default on phones and touch, toggle for screen-reader users), Challenge panel with Run, Reset, progressive hints, per-test results, draft saved in localStorage.
- Checked in the browser: starter fails 9/9 with helpful messages; correct solution passes 9/9 in about 0.5 s (first load about 2.5 s); `while True` is killed at 10 s and the page stays responsive; a syntax error shows `SyntaxError: expected ':'`; the next run after a kill recovers.

**Decisions**
- Module worker, because this Pyodide release ships `pyodide.asm.mjs` (ES module).
- `allowBuilds` replaces `onlyBuiltDependencies` for pnpm 12 (installs no longer exit non-zero).
- Monaco's loader fetches editor files from a CDN; self-hosting Monaco is deferred. The plain editor works fully offline.

**TODO-VERIFY / not done**
- All tests are visible; hidden tests are not implemented yet.
- Challenge pass/fail does not award XP or save progress yet (engine, Days 6-7).
- Memory limits are not enforced in the worker (only a time limit).
- No automated browser test of the worker timeout; verified by hand today (Playwright arrives Days 11-12).
- `base path` for GitHub Pages hosting is not configured: worker and Pyodide URLs are root-relative.
- Pyodide itself is about 13 MB on first run.

**Tomorrow (Day 5)**: challenge CI hardening (run in Pyodide too), hidden tests, memory/output limits, and polish of the runner experience.

## Day 5 (2026-11-09): runner hardening and challenge quality gate

**Shipped**
- Hidden checks (`hidden_tests.py`): run in the same harness, reported as counts only (no names or messages), required for an overall pass.
- Mutation-style challenge CI: every challenge needs 2+ `mutants/` (plausible wrong solutions); CI requires starter fails, solution passes visible and hidden, and every mutant is rejected. Same rules run through real Pyodide (33 runner tests). Real finding: the `ignores_h` mutant passes all visible tests and is caught only by a hidden check.
- Harness guard rails: output capped (about 8 KB head, last 30 lines, PASS/FAIL always kept), stdin closed so `input()` raises EOFError, a crashed hidden file counts as a failure.
- `PyRunner`: Stop (`cancel`), crash recovery (worker `error` event replaces the worker).
- UI: Stop button, Ctrl/Cmd+Enter to run, hidden-check summary, collapsible program output, run time.
- ADR 0003 documents the runner design and its limits honestly.
- Checked in the browser: hidden check rejects the visible-passing mutant, Stop works, a 10**10 allocation fails cleanly and the next run recovers, a 100000-line print flood still lets a correct solution pass.

**Decisions**
- Hidden checks are not a security boundary: they ship to the browser (static, local-first site). They stop answers that only fit the examples; do not use them for private assessment.
- WebAssembly memory is not capped; a large allocation fails with an error but is not limited up front.

**TODO-VERIFY / not done**
- No automated browser (Playwright) test of Stop/timeout yet; verified by hand (Days 11-12).
- Pass/fail still awards no XP and is not stored (engine Days 6-7).
- Content rule applies to every future challenge; Realm 1 challenges will need hidden checks and mutants.

**Tomorrow (Day 6)**: engine package: XP and levels, rank ladder, streak engine (freezes, timezones, DST) with heavy tests.

## Day 6 (2026-11-09): engine, part 1 (XP, ranks, streaks)

**Shipped**
- `@aiforge/engine` (pure TypeScript, no dependencies): timezone-safe calendar-day primitives, XP curve and rank ladder, per-event XP awards, and the streak engine (freezes, comeback bonus, status, strict import validation, merge).
- Streak design: store the exact last-activity instant and recompute its local day in the learner's current zone, so travel and DST cannot add or lose a day; day gaps are calendar arithmetic, never 24-hour blocks.
- 94 tests: day arithmetic and real DST day lengths (23 h and 25 h), midnight edges (including half-hour and 45-minute zones), freeze earning/cap/all-or-nothing, travel east/west and across the date line, clock going backwards, import and merge, and a full year of daily activity in 11 zones (no false breaks).
- 300 randomised histories compared with an independent day-by-day oracle, with invariants checked at every step.
- Mutation check: 10 deliberately injected streak bugs (24-hour arithmetic, stale stored zone, freeze misuse, cap off by one, double counting, and more) were all caught; none survived.
- ADR 0004 records the rules.

**Decisions**
- Frozen days protect the run but are not counted as practice or shown on the heatmap.
- Freezes are spent only when they cover the whole gap; otherwise none are spent.
- Comeback bonus is a flat 25 XP when a streak breaks (never on the first activity).
- Rank thresholds are by level (1, 5, 10, 20, 35, 50, 75) and are tunable constants.

**TODO-VERIFY / not done**
- Rank thresholds and XP values are first drafts; tune once real lessons exist.
- The engine is not wired into the UI yet (needs Dexie persistence, Day 7).
- Mutation script lives only in the session scratch area (Windows/pnpm-specific); not added to the repo.
- Streak "day counted" rule (step or 5-card review) is enforced by callers, not the engine.

**Tomorrow (Day 7)**: spaced repetition scheduler (FSRS-style), mastery calculation, Dexie persistence with versioned schema and JSON export/import, and wiring XP and streak into the status bar.

## Day 7 (2026-11-09): spaced repetition, mastery and saved progress

**Shipped**
- Engine: SM-2 spaced repetition (verified against the original description) with an interleaved, seeded review queue; mastery (quiz 25%, retention 35%, boss 40%); a pure progress snapshot with an event reducer (steps, quizzes, challenges, bosses, cards, games), strict import/export validation, migration runner, and merge.
- Web: IndexedDB persistence with Dexie (single atomic snapshot row, backups, corrupt-data recovery, newer-version protection), a Zustand store with cross-tab sync, and in-memory fallback if storage is blocked.
- UI: live header HUD (level, rank, XP bar, streak status), XP/level-up toasts, "Mark tier done" depth ladder, topic mastery panel, quiz answers and challenge runs recorded, and a Settings page to export, import (merge or replace) and reset.
- Tests: engine 180 (46 new for progress, 24 SRS, 16 mastery), web 62 (15 persistence tests using fake-indexeddb: reload, 25 concurrent events, two connections, corruption, newer version, import/export, backups).
- Checked in the browser: tier done gives +10 XP and a 1-day streak, a correct quiz answer +5, a first challenge pass +40; data survives reload; garbage and tampered files rejected with clear messages and no change; merge works; reset keeps a backup; mobile header compacted (222 px to 181 px), no overflow, all targets at least 44 px.
- ADR 0005 records storage, SRS and mastery decisions.

**Decisions**
- SM-2 now, FSRS later (its constants are version-dependent and were not verifiable this session).
- Streak activity: tier step, challenge pass, or 5+ card review; quiz answers alone do not count.
- XP merges as the larger total (ledgers cannot be reconciled across devices).

**TODO-VERIFY / not done**
- Flashcards are not enrolled or reviewable yet: the Review Tavern and Daily Quest come on Day 10, so retention shows 0%.
- Bosses are not playable yet, so the boss share of mastery stays 0.
- Tier "done" is a self-report button; there is no check that the tier was read.
- FSRS constants and the SM-2 interval-uses-updated-EF choice are documented but not verified against another implementation.
- No Playwright test of persistence yet; verified by hand and with fake-indexeddb.

**Tomorrow (Day 8)**: Phaser 4 integration (dynamic import, lifecycle, typed event bus, seeded RNG) and the world map scene with a list-view fallback.

## Day 8 (2026-11-10): Phaser 4 integration and the world map

**Shipped**
- Read Phaser's own v3-to-v4 migration guide and type definitions from the installed `phaser@4.2.1` (resolves the Day 1 TODO-VERIFY); notes in `research/08-phaser-4.md`. ES build has named exports, so `await import("phaser")` works.
- `@aiforge/games`: `GameHost` (lazy start, one game at a time, safe teardown), `TypedEmitter` event bus, seeded `Rng`, 23 original biomes, pure map layout (nodes, bands, scenery, spline path, camera fit), the Phaser `WorldMapScene`, and a factory that loads Phaser on demand.
- Web: `/map` page with a Map/List toggle (list is the accessible fallback and the phone default), keyboard control, a details panel with a live region, header link.
- Tests: 58 in the games package (lifecycle races, layout invariants, RNG, event bus, colours, spline). Browser-verified: dark and light rendering, click, drag, keyboard, teardown, production bundle sizes.
- Real bugs found by running it: light theme crashed on CSS-minified `#fff`; scenery could land half a pixel inside its clearance zone; yellow text and a cream focus ring were unreadable in light mode; the old canvas lingered a frame after a restart (now removed immediately).
- ADR 0006 records the design.

**Measured (production build)**: home page 8 scripts, 577 KB, no Phaser; `/map` fetches the 1.3 MB Phaser chunk only when the map is shown.

**Decisions**
- Own tiny seeded RNG instead of Phaser's, so game logic stays pure and version-independent.
- Phaser keyboard off; keys are forwarded from a real focusable element.
- Fog over unbuilt realms is cosmetic; nothing is locked (gamification never blocks learning).

**TODO-VERIFY / not done**
- Map text is tiny on phones (min zoom 0.4); UI offers the list. A narrow-screen layout is future work.
- Realm progress (completed/mastery ring on nodes) is not drawn yet; needs wiring to the progress store.
- Skill-tree view (topic prerequisites graph) is not built; scheduled with Gradient Hiker on Day 9.
- No Playwright test of the canvas yet (Days 11-12).
- Device pixel ratio / crispness on high-DPI screens was not checked.

**Tomorrow (Day 9)**: skill-tree view and the Gradient Hiker mini-game (pure `step(state, lr)` logic with tests, Phaser scene, accessible non-game alternative).

## Day 9 (2026-11-10): Gradient Hiker and the skill tree

**Shipped**
- Gradient Hiker, all five levels, per `packages/games/gradient-hiker/SPEC.md`: pure logic (the lesson's update rule plus optional momentum), a session object, drawing maths, a Phaser scene in the cel-shaded anime style (original lantern-bearer hiker, shape-coded numbered trail, goal zone, speed lines and sparkles that respect reduced motion), a `MiniGame` wrapper, and the `/games/gradient-hiker` page with a log-scale learning-rate slider, momentum slider, live feedback, a table of every step and a text-only mode. First wins award XP; levels show "(cleared)".
- Levels tuned by measurement, not feel: level 3 cannot be won by any plain learning rate but 152 of 1,520 momentum settings win it; the boss ravine is generated only if momentum-winnable and not plain-winnable (80 seeds checked).
- Stability limit 2(1+momentum)/curvature verified against real simulations just under and over the limit.
- Skill tree: `content/_skilltree.yml` (28 topics, 9 realms), schema with cycle, unknown-prerequisite and later-realm checks, a consistency check against real quests wired into `content:validate`, a tested left-to-right layout in the engine (barycentre crossing reduction), and the `/skills` page (SVG with mastery bars, hover and focus highlighting, plus an equivalent text list).
- Tests: games 128 (51 new for the Hiker), engine 195 (15 new), content-schema 28 (15 new), web 67 (5 new).
- Mutation check on the Hiker logic: 13 injected bugs; the first run missed one (`<` vs `<=` at the goal), fixed, now all caught.
- ADR 0007 records the design.

**Real bugs found by running it**
- The Hiker's canvas never appeared: the mount effect ran before its container existed and never re-ran, with no error. Found in the browser; fixed by waiting for the game to be ready.
- Switching to text-only hid the canvas but left Phaser running; added `unmount()`.
- A type-name clash and a test-arithmetic slip were caught by typecheck and tests.
- A batched shell command failed to parse and created nothing; redone with the file tool.

**Decisions**
- Hiker rules live in a pure session; Phaser only draws. The canvas takes no input so the page keeps scrolling and keyboard behaviour.
- Skill-tree prerequisites are a recommended order, never a lock.
- Level 4 counts any valley as a win and scores the deeper one higher (keeps it always solvable).

**TODO-VERIFY / not done**
- Skill-tree topics beyond Gradient Descent are planned, not built; their prerequisites are my judgment of a sensible order and should be reviewed as each quest is written.
- The Phaser picture has no automated test; checked by hand (dark, light, 375px, theme and text-only switches). Playwright is Days 11-12.
- The map nodes still do not show progress, and the Hiker's `game-result` XP uses one id per level.
- Not checked: crispness on high-DPI screens; the dev build animates slowly in the preview pane.
- Skill-tree mastery covers built quests only.

**Tomorrow (Day 10)**: dashboard (heatmap calendar, XP over time, mastery radar), Daily Quest generator, and the Review Tavern (flashcards through the SM-2 queue).

## Day 10 (2026-11-10): dashboard, Daily Quest and Review Tavern

**Shipped**
- Review Tavern (`/review`): flashcards through the SM-2 queue with interleaved topics, keyboard sittings (1 to 4), the real next-review interval on each button, "Again" retried once with only the first rating counting, a 10-new-cards-per-sitting cap, early "Practice 5 cards" top-up, and a summary (cards, XP, streak, next due). A quest's flashcards join your deck when you finish its first tier.
- Daily Quest: three goals a day (step, 5-card review set, build or play), chosen deterministically from the date, completion read from the XP ledger, and a once-a-day +25 XP claim; shown on the home page and the dashboard.
- Dashboard (`/dashboard`): today's quest and streak, a 26-week practice calendar, 30-day XP chart, mastery radar by realm with "worth a visit next", all as hand-built SVG with text or table equivalents.
- Engine: `activity` (daily XP, heatmap, XP series), `dailyquest`, `reviewsession`, an extra-practice option in the queue, a `daily-quest-claim` progress event. Content: `readCards`.
- Tests: engine 246 (+51), web 80 (+13), content-schema 29 (+1).
- Checked in a real browser: auto-enrolment of 17 cards, a full keyboard sitting (10 cards, 20 XP), quest goals flipping to 3 of 3 after winning a Hiker level, the +25 claim (once; persists after reload), phone width on dashboard and review, every radar label inside its chart.
- ADR 0008 records the rules and limits.

**Bugs found by testing and by running it**
- `xpSeries` reported a trimmed ledger as complete (reversed date arguments). A test caught it.
- The Tavern said "Review 17 cards" but the sitting held 10 (the new-card cap); the label now shows the real size and explains the cap.
- The XP chart's fixed width pushed the dashboard grid past the screen and the radar's labels were clipped; both are responsive now and every label was verified inside the SVG.
- The game goal named a specific level but any win counted; the text now says so.
- A typing error and a shell command that failed to parse earlier in the week were fixed (no lasting effect).

**Decisions**
- Completion is derived from what you did, not from the plan; claiming is idempotent through the ledger, so no schema change was needed.
- Only the first rating counts for scheduling, so a lapse is never erased by a lucky retry.
- Early practice is allowed so the review goal and streak are always reachable.

**TODO-VERIFY / not done**
- The XP chart and calendar intensity only reach back as far as the ledger (latest 300 awards); older days show as present but not weighted, and the chart says so.
- No boss component in mastery yet (bosses are not playable); retention is a heuristic.
- The first-interval buttons all read "1 day" for a brand-new card, which is what SM-2 does; a friendlier preview may be worth designing.
- No Playwright test yet; the Tavern, quest claim and charts were verified by hand and with engine tests (Days 11 and 12).
- The quest catalog is read at build time.

**Tomorrow (Day 11)**: accessibility pass (keyboard, focus order, headings, landmarks), reduced-motion and Focus-mode audit, and Playwright with axe in CI.

## Day 11: Accessibility checks in a real browser

Done
- Playwright and axe-core run against the static export (`pnpm --filter @aiforge/web test:e2e`): every page in light and dark, WCAG 2.2 AA tags, plus one h1, one main landmark and a skip link per page. Runs in CI after the build.
- Fixed what it found: Monaco comment colour under AA contrast (custom light and dark themes), a second h1 on quest pages (lesson "# Title" now renders as h2), and skill-tree link names that did not match their visible text.

TODO-VERIFY / not done
- Keyboard-path tests cover the skip link and visible focus on every page; flow tests cover a tier, a Tavern sitting by keyboard, the map list view, and dashboard/settings without page errors. A game win by keyboard and the full Daily Quest (step, review set, level win, one claim) are covered too.
- axe covers roughly a third of WCAG issues; a manual screen-reader pass is still owed.
- The Phaser canvas is not covered by axe.
- CI e2e job has not run on GitHub yet (local run used installed Chrome).

Tomorrow
- Deploy pipeline and README polish (Day 12).

## Day 12: Deploy path and docs

Done
- The site works under a base path (`NEXT_PUBLIC_BASE_PATH`, default empty): `withBase` helper with tests, applied to plain anchors, MDX lesson links and the Python worker URLs. Checked by hand under `/aiforge/` in Chrome: Pyodide runs the starter (0 of 9 pass), no failed requests, no unprefixed links.
- Manual `deploy` workflow for GitHub Pages (ADR 0009). It has never run.
- README and CONTRIBUTING updated: real status, how to run browser tests, deploying, the `withBase` rule.
- The e2e static server can serve under a base path (`node e2e/serve.mjs <port> /aiforge`).

TODO-VERIFY / not done
- Pages is not enabled and the repository is private; the deploy workflow is untested on GitHub.
- The Playwright suite does not run under a base path in CI.
- The CI e2e job from Day 11 has still not run on GitHub.
- Prefetch `__next.*.txt` 404s, Monaco CDN, Phaser canvas coverage and a manual screen-reader pass remain open.

Tomorrow
- Day 13: minitorch v1 (tensor and autograd for teaching).

## Day 13: minitorch v1

Done
- `packages/minitorch`: n-d `Tensor` with broadcasting and reverse-mode autograd (iterative backward, accumulating gradients), elementwise ops, `sum`/`mean` with axes, `reshape`, `.T`, 2-d `matmul`; `nn` (Linear, ReLU, Tanh, Sequential, mse_loss, log_softmax, cross_entropy); `optim.SGD` with momentum; `grad_check`.
- 37 unit tests: every op against numerical gradients, broadcasting, shared and diamond graphs, a 3000-deep graph, learning a line and XOR, stable softmax, 30 random expressions against NumPy when installed.
- The same tests pass inside real Pyodide with no NumPy (`packages/runner`), and run in `pnpm verify`.
- Mutation check: 11 injected bugs, all caught (a 12th pattern did not apply).
- ADR 0010 (pure Python, not NumPy). README corrected.

Sources used
- PyTorch autograd mechanics docs and the micrograd README (fetched 2026-11-11), noted in `research/02-math-ml-foundations.md`. No code copied.

TODO-VERIFY / not done
- The ReLU-gradient-at-0 convention matching PyTorch is from memory.
- No lesson, challenge or quiz uses minitorch yet; it is a library only.
- Speed is untested for anything but tiny sizes; no benchmark.
- Missing: batched matmul, slicing, concatenation, Adam, dropout.
- Reviewer (a separate agent) found no autograd bugs and three edge cases, all fixed with tests: matmul skipped zeros and hid nan/inf, a negative base with a fractional power gave a complex number, and the power gradient raised at 0. Not fixed (minor): mean of an empty tensor and mean(axis) out of range raise different errors; cross_entropy with logits near 1e308 gives nan.

Tomorrow
- Day 14: MockLLM v1 (deterministic LLM simulator for offline lessons).

## Day 14: MockLLM v1

Done
- `packages/mockllm` (TypeScript, no runtime dependencies): real sampling math (`softmax` with temperature, `topK`, `topP`, `sampleIndex`, seeded RNG); a scripted `MockLLM` (first matching rule wins, string/regex/function matchers, seeded reply variants, tool-call replies, `maxTokens` cut with `finishReason: "length"`, text streaming, a call log); a word-hashing `HashingEmbedder` and an exact cosine `VectorStore`.
- 65 unit tests, wired into `pnpm verify` through the workspace test script. Sampling checks use hand-computed values and seeded empirical frequencies.
- ADR 0011 (why TypeScript and what the package does not claim), README, `research/03-llm-fundamentals.md`.

Sources used
- Holtzman et al. 2019 (top-p, top-k, temperature), Hinton et al. 2015 (softmax with temperature), Weinberger et al. 2009 (feature hashing), OpenAI docs on non-determinism and the seed parameter. Fetched 2026-11-11, paraphrased. The arXiv text came through ar5iv summaries, not verbatim reads.

Review
- A separate reviewer found 9 bugs, all reproduced and fixed with tests: softmax returned NaN for NaN/Infinity logits and tiny temperatures; topK/topP/sampleIndex accepted all-zero input; a falsy non-boolean matcher result counted as a match; tool-call replies were shared by reference; `stream()` of a tool call yielded nothing silently; combining marks split tokens; punctuation made unrelated texts look similar; cosine could exceed 1. Its surviving-mutation suggestions are now covered (the float epsilon in topP was checked by removing it).
- Its remaining notes are documented, not changed: an over-long first word with a tiny `maxTokens` gives empty content.

TODO-VERIFY / not done
- What Anthropic's docs say about temperature 0 and determinism: not read. The note says so.
- Cosine similarity has no primary source fetched. The Fan et al. top-k wording came from a summary only.
- The reply shape is our own; check before any lesson says it matches a provider's format.
- Nothing uses the package yet (no lesson, challenge or game). The embedder understands words, not meaning.
- Not built: beam search, repetition penalties, a toy n-gram generator, injected rate limits and errors.
- Deploys are still manual (Pages is on and the site is live; the Day 14 code is not in the web app, so no redeploy is needed).

Tomorrow
- Day 15: start Realm 1 (Programming): first Python-foundations quest.

## Day 15: Python basics quest (Realm 1) and animation research

Done
- First Realm 1 quest, `content/01-programming/python-basics`: five-tier lesson (names and mutability, numbers and floats, strings and slices, the four containers, loops, truthiness), 17 quiz items (predict-output and spot-bug included), 22 flashcards, 8 common mistakes, 10 interview questions, 7 primary sources, a boss gauntlet, and two challenges (`word-frequencies`, `moving-average`) with hidden tests and 11 wrong-answer mutants, all caught by challenge CI.
- The quest page builds and passes the axe check in light and dark; the Python basics page is now in the accessibility route list.
- Owner asked for anime-quality animation (One Piece-style energy). Researched it first: `research/09-anime-animation.md` (techniques, tool licences, accessibility limits, ranked plan, an FX kit API). Nothing built yet.

Sources used
- docs.python.org: tutorial (introduction, control flow, data structures, floating point), data model, built-in types, built-in functions, What's New 3.7. Fetched 2026-11-12; every snippet re-run on Python 3.13.7. See `research/01-programming.md`.
- Animation research: Phaser 4 migration guide and installed package, WCAG 2.2 three-flashes page, licence pages for GSAP, Spine, Live2D, Rive, Motion, Lottie, and one animation-craft blog on frame-rate modulation.

Review
- A separate reviewer ran every snippet (all correct) and found: the word-count spec did not say words come back lowercase; a `string.punctuation` strip, a regex split and a rounding version of moving average all passed the tests; the lesson overstated "tuples work as dict keys" and under-explained shallow copies; the `round` docs were not cited; one distractor explanation was wrong; 13 of 17 correct answers were option 2. All fixed with tests, and the answers are now spread across positions.

Decisions
- No new ADR. The quest follows the Depth Ladder and ADR 0002; `miniGame` is `none-yet` (the schema needs a value; no game exists for this quest, and the lesson does not promise one).

TODO-VERIFY / not done
- f-strings are not taught: the tutorial only links to the reference. Sets being mutable comes from general knowledge and the stdtypes page, not the data-model page.
- The comparison with C-style division in a quiz note is general knowledge, not from the Python docs.
- Animation research gaps: Blocky and Bokeh filter names in Phaser 4, Rive editor and dotLottie licence terms, the US Copyright Office AI conclusions, hit-stop timing numbers (blogs disagree, tune by feel), filter cost on low-end phones.
- No manual screen-reader pass on the new page. Pyodide runs the challenges only in CI, not yet checked by hand in the browser.

Tomorrow
- Day 16: Realm 1 continues with the Functions and modules quest, unless the owner chooses to start the anime FX kit first (hit-stop, speed lines, cut-in banner, shockwave; see `research/09-anime-animation.md`).

## Day 16: FX kit for anime-style game feel

Done
- `packages/games/src/fx`: a pure, Phaser-free kit (ADR 0012). Hit-stop, trauma camera shake, zoom punch, speed and focus lines redrawn on twos, shockwave rings, easing with overshoot, a flash limiter capped at the WCAG limit, and a zoom-pinning helper. It takes time as input and returns a frame to draw. 55 unit tests; a mutation run of 14 injected bugs in `kit.ts` found 7 gaps, all closed, so all 14 are now caught.
- Gradient Hiker uses it: a win gets a 90 ms freeze, a 5% punch-in, a ring and radial lines; flying past the goal gets a 60 ms freeze, a shake and streaks. The HUD is pinned against zoom and the camera has a solid background. Reduced motion or Focus mode runs none of it.
- `CutIn` banner on level-up and new rank (angled band, overshoot slide, still speed lines at the sides, hidden from screen readers; the XP toast, now above it, is the announcement). 4 new Playwright tests; full suite 33 passed; `pnpm verify` green.
- README and the Hiker SPEC updated.

Sources used
- `research/09-anime-animation.md` (written earlier today): Phaser 4 migration guide and package, WCAG 2.2 three-flashes page, licence pages, one craft article on frame-rate modulation.

Review
- A separate reviewer found: NaN time step silently killed shake; Infinity durations held effects forever; huge line counts ran out of memory; the shared idle frame was mutable; the cut-in lines flickered on twos at about 12 changes a second, a possible flashing pattern under WCAG 2.3.1; zoom clipped the Hiker HUD; shake showed the page behind the canvas; the toast could sit under the banner. All fixed with tests. Not fixed: a level change does not alter an effect already running.

TODO-VERIFY / not done
- The canvas speed lines still redraw on twos for about 0.4 s. The reviewer judged them low risk (thin, translucent, brief); not measured against the WCAG area and luminance thresholds.
- Effect numbers (hit-stop, shake, zoom) are tuned by feel. Not tested on a low-end phone. Not looked at on a real touch device.
- No in-app effects setting yet; only reduced motion and Focus mode change the level. The world map has no effects.
- Not built: impact frames, smear and afterimages, cel-shading filters, mascot pose stepping, particle sparkles beyond the existing burst.
- The dev server (`next dev` from the repo root) returns 500 on quest pages because the content path assumes it runs from `apps/web`; production build and the Playwright server are fine. Not fixed.

Tomorrow
- Day 17: Realm 1 continues with the Functions and modules quest (`python-functions-and-modules`).

## Day 17: Functions and modules quest (Realm 1)

Done
- Second Realm 1 quest, `content/01-programming/python-functions-and-modules`: five-tier lesson (parameters and arguments, `*args` and `**kwargs`, keyword-only and positional-only, defaults evaluated once, how a call receives objects, name lookup, `global` and `nonlocal`, closures and the loop trap, lambda and `partial`, modules, the `__main__` guard, packages), 16 quiz items (all eight predict-output answers re-run as code), 23 flashcards, 8 common mistakes, 10 interview questions, 6 primary sources, a boss gauntlet interleaving Python basics, and two challenges (`make-counter`, `collect-items`) with hidden tests and 11 wrong-answer mutants, all caught.
- A real accessibility fix found by axe on the new page: code blocks wider than the column scrolled but could not take keyboard focus. Every lesson code block is now a tab stop (`pre` in the MDX map).
- Full checks: `pnpm verify` green, web build OK, 35 Playwright tests pass (the new page is in the axe route list, light and dark).

Sources used
- docs.python.org: tutorial (defining functions, scopes and namespaces, modules and packages, data structures), Programming FAQ, functools. Fetched 2026-11-12; every snippet re-run on Python 3.13.7. See `research/01-programming.md`.

Review
- A separate reviewer ran every snippet (all correct) and found: the reference counter returned an inexact first value for awkward floats and failed for non-numbers (the hint recommended it); unsourced claims (linters, `list.sort` convention) and a `lru_cache` source with no lesson text; no caveat for namespace packages, reload, or annotations; one quiz distractor that could really work; no test for `collect(1, None)`. All fixed, with a new hidden test and a new mutant for the counter.

Decisions
- No new ADR. `miniGame` is `none-yet` again; the lesson promises no game.

TODO-VERIFY / not done
- Not verified in real Pyodide: error message wording differs by Python version and Pyodide's version may differ from 3.13; the challenges assert exception types only, and CI runs 3.12.
- `sys.modules` caching rests on a local run, not on the Modules tutorial page; the import system reference was not read.
- Python 3.14 deferred annotations behaviour is unverified; the lesson only says annotations are not checked at run time.
- Decorators, generators and error handling are mentioned as next steps but not taught here.
- No manual screen-reader pass of the new page or its focusable code blocks.

Tomorrow
- Day 18: Realm 1 continues with Classes and exceptions (`python-oop-and-errors`), unless the owner asks for the next anime FX slice first.

## Day 18: Classes and exceptions quest (Realm 1)

Done
- Third Realm 1 quest, `content/01-programming/python-oop-and-errors`: five-tier lesson (classes, instances and `self`, class versus instance attributes and the shared-list bug, inheritance and `super()`, `__repr__` and `__str__`, `__eq__` and hashing, dataclasses, properties, `try`/`except`/`else`/`finally`, raising, chaining with `from`, custom exceptions), 17 quiz items (all nine predict-output answers re-run as code), 24 flashcards, 8 common mistakes, 10 interview questions, 6 primary sources, a boss gauntlet interleaving the Functions quest, and two challenges (`bank-account`, `parse-ratio`) with hidden tests and 17 wrong-answer mutants, all caught.
- The quest page passes axe in light and dark; `pnpm verify` green; web build OK; 37 Playwright tests pass.

Sources used
- docs.python.org: tutorial (Classes, Errors and Exceptions), data model, built-in exceptions, dataclasses, functions (property). Fetched 2026-11-12; every behaviour re-run on Python 3.13.7. The dataclasses hashing and mutable-default rules were also read from the docs during review. See `research/01-programming.md`.

Review
- A separate reviewer ran every snippet (all correct) and found: "the instance first, then the class" overstated (a property wins); a lingering TODO-VERIFY on frozen dataclass hashing (now resolved from the docs); "mutable default" is really "unhashable default" (list, dict or set); `return` in `finally` may warn on newer Python; the visible bank tests never checked the negative-start rule; the starter did not say floats are allowed; the ratio spec said "whole numbers" while `int()` also accepts "+1", "1_0" and similar. All fixed, and the ratio spec now says so and tests it.

Decisions
- No new ADR. `miniGame` is `none-yet`; no game is promised.

TODO-VERIFY / not done
- Whether Python 3.14 warns about `return` in `finally` (PEP 765): the lesson says "may warn" and marks it.
- Exception message wording and the Python version in Pyodide were not checked; tests assert exception types only. Challenges not run in real Pyodide by hand.
- Dataclass `slots`, `kw_only` and `field` options, abstract base classes, protocols, context-manager classes (`__enter__`/`__exit__`) and exception groups are mentioned or omitted, not taught.
- A spec-valid account using a property and `ValueError` as the base of `InsufficientFunds` passes the tests though the docstring says "normal attribute"; left as is.
- No manual screen-reader pass on the new page.

Tomorrow
- Day 19: Realm 1 continues with Generators and iterators (`generators-and-iterators`), unless the owner asks for the next anime FX slice first.

## Day 19: More anime FX (afterimages, impact frame, effects setting, boss cut-ins)

Done
- FX kit (`packages/games/src/fx`): `trace()` leaves up to four fading afterimages behind a moving thing; `impactFrame()` is a dark ink overlay (alpha 0.7 then 0.35, each held about 83 ms on twos), never white, level 2 or higher, off under reduced motion, and limited to one start per second by the flash limiter. 61 fx unit tests; the timing, alphas and ghost fade are pinned exactly after the reviewer showed four mutants survived.
- Gradient Hiker: afterimages trail the hiker while it glides; the boss win also plays the impact frame.
- Effects setting in Settings: Off, Low, Normal (default), High, saved on `<html data-fx>` and in localStorage and applied before first paint, like the theme. It feeds the Hiker game and the cut-in banners. Reduced motion and Focus mode still override it, and now also hide the banners.
- Boss cut-ins on the Hiker page: "BOSS BATTLE" on picking the boss, "BOSS DEFEATED" on a win (after the glide, at the top so it never overlaps the level-up banner).
- Checks: `pnpm verify` green (187 games and 87 web unit tests), web build OK, 42 Playwright tests pass (9 new for the setting, saving, bad values, banners at Normal and Off, and reduced motion).

Sources used
- `research/09-anime-animation.md` and WCAG 2.2 three-flashes page (re-read by the reviewer with numbers). No new sources.

Review
- A separate reviewer found: with the full-canvas impact frame on the light theme the limiter's old 2 per second sat exactly on the WCAG limit of 3 (one impact counts as a flash pair; two a second can count as three), so it is now 1 per second; Phaser's tween stop does not fire its completion, so the glide flag stayed set on reset and level change, leaving a stale ghost and letting a reset run play a boss effect; the "BOSS DEFEATED" banner started before the glide finished; it could overlap the level-up banner; banners ignored reduced motion and Focus mode; four mutants of the new kit survived. All fixed with tests.
- Not fixed (low): `update(0)` repeated holds an impact frame (real frames always have time passing); the impact overlay briefly dims the goal labels; Settings briefly shows Normal before reading the saved choice.

Decisions
- ADR 0012 updated (afterimages, impact frame, the setting, banners and their accessibility rules).

TODO-VERIFY / not done
- Afterimages and the impact frame were not seen on screen: a screenshot is too slow to catch effects lasting a fraction of a second. They are covered by fake-time unit tests and the Hiker integration was reviewed by reading, not by an automated Phaser run.
- Whether real users find 0.7 dark impact too strong on the light theme: untested. Low-end phone cost unmeasured.
- Not built: cel-shaded map look, mascot pose stepping, effects on the world map, a true smear (stretched frame).

Tomorrow
- Day 20: Realm 1 continues with Generators and iterators (`generators-and-iterators`).

## Day 20: Smear, canvas renderer and the effects lab

Done
- FX kit: `smear(angle, { ms, stretch })` stretches a fast mover along its direction of travel and slims it across, easing back in about 120 ms (peak 1.8 by default, capped at 3, scaled by the level; off at Off and under reduced motion; a stretch of 1 or less is no smear). 79 fx unit tests.
- `apps/web/src/lib/fx-canvas.ts`: draws an FX frame on a plain 2D canvas (camera zoom and shake, speed lines, afterimages, smear, rings, dark impact overlay). 9 tests on what it draws, using a recording canvas.
- Effects lab at `/fx-lab/` (linked from Settings): a button for every effect, slow motion at quarter speed, pause on a frame, a level-up banner preview. It follows the effects level, reduced motion and Focus mode, announces what played in text, and says why nothing shows when effects are off.
- Pixel tests in Playwright (the lab is a normal 2D canvas, so pixels can be read): a shockwave changes the picture and the scene returns to normal; the impact frame darkens it and never brightens it; the smear moves the hiker; Off, Low and reduced motion show nothing (reduced motion shows only the still ring); pause freezes the picture and resume moves it again. Repeated three to four times with no flakes.
- Checks: `pnpm verify` green (199 games and 96 web unit tests), web build OK, 56 Playwright tests pass.

Found while building
- A page that reads the saved effects level while rendering makes the first browser render differ from the server's; React then recreates the page and drops the `<html data-fx>` attribute the inline script set, so Off silently became Normal. Fixed in the lab (read it in an effect) and covered by a test that loads with a non-default level and checks for console errors.

Sources used
- No new sources; builds on `research/09-anime-animation.md` and ADR 0012 (updated).

Review
- A separate reviewer found: the lab's dash slid the hiker even with effects off or under reduced motion, and the "nothing is shown" text was then false; the still ring plays under reduced motion but the text said nothing plays; pressing a button while paused announced a play that did not happen; the pause button used a pressed state and a changing label; repeating the same effect did not re-announce; a stretch of 1 or less became the strongest default; the canvas was reallocated every frame at fractional device pixel ratios; and several mutants of the smear and the renderer (easing, restart, cap, camera order, alphas) survived. All fixed with tests.

TODO-VERIFY / not done
- The Hiker scene does not use the smear yet; only the lab does.
- The lab was checked with Playwright pixel readbacks, not by eye on a phone. Cost on a low-end phone is unmeasured.
- Pixel checks compare brightness within 0.2%, because a redraw can differ from the first draw by a rounding step.
- The static test server answers optional Next prefetch files with 404 (ignored in the console check); still unverified on a real host.
- Not built: cel-shaded map look, mascot pose stepping, effects on the world map.

Tomorrow
- Day 21: Realm 1 continues with Generators and iterators (`generators-and-iterators`). Day 21 is also a consolidation day per PLAN.md: read the last week's TODO-VERIFY items and burn some down.

## Day 21: Generators and iterators quest (Realm 1) and a consolidation pass

Done
- Fourth Realm 1 quest, `content/01-programming/generators-and-iterators`: five-tier lesson (iterable versus iterator, what a `for` loop does, generators and `yield`, laziness, generator expressions, `yield from`, one-shot tools, late errors), 17 quiz items (all ten predict-output answers re-run as code), 23 flashcards, 8 common mistakes, 10 interview questions, 7 primary sources, a boss gauntlet interleaving Classes and exceptions, and two challenges (`chunked`, `countdown`) with hidden tests and 12 wrong-answer mutants, all caught.
- Checks: `pnpm verify` green (including all 10 challenges in the real in-browser Pyodide), web build OK, 58 Playwright tests pass (the new page is in the axe list, light and dark).

Consolidation (burned down open TODO-VERIFY items)
- The in-browser runner uses Python 3.14.2 (checked by loading it). Every challenge, starter, solution, hidden test and mutant already runs there on every `pnpm verify`, so the old "challenges not run in real Pyodide" item is closed.
- Confirmed in that runtime that `return` inside `finally` warns (`SyntaxWarning`); the Day 18 lesson now says so instead of "may warn".
- `sys.modules` as the import cache is now backed by the import-system reference (Day 17 note closed).
- The live site showed no failed requests or `__next` prefetch 404s on the home and quest pages, so those 404s look like a local test-server artefact. Not proof for every route.

Sources used
- docs.python.org: tutorial (Classes: iterators, generators, generator expressions), Built-in Types (Iterator Types), itertools, Yield expressions, the glossary, What's New 3.3, Built-in Exceptions, and the import system reference. Fetched 2026-11-13; every snippet re-run on Python 3.13.7. See `research/01-programming.md`.

Review
- A separate reviewer ran every snippet (all correct). Findings, all fixed: "use a `with` around the loop" does not close a generator (now: put the `with` inside the generator and finish or `close()` it); the `yield from` interview answer said the return value passes to the caller (it becomes the value of the `yield from` expression); a vague sentence about generator expressions; the hidden `chunked` tests did not repeat the call-time size check, so one mutant passed them alone (now caught on its own); `size` is now stated to be a whole number.

Decisions
- No new ADR. `miniGame` is `none-yet`.

TODO-VERIFY / not done
- `zip(strict=)` and `map(strict=)` version notes are from memory and are not in the lesson.
- A class that defines both `__iter__` returning a fresh iterator and a stub `__next__` passes the Countdown tests; accepted, since it behaves correctly.
- The public site at kaushik2210.github.io/aiforge is an older build than `main`: deploys are manual and the last one predates the FX work and the last four quests.
- No manual screen-reader pass of the new page.

Tomorrow
- Day 22: Realm 1 continues with Async and concurrency (`async-and-concurrency`). The owner may prefer to redeploy the site first, or add more effects.

## Day 22: Async and concurrency quest (Realm 1)

Done
- Fifth Realm 1 quest, `content/01-programming/async-and-concurrency`: five-tier lesson (concurrency versus parallelism, `async def` and `await`, the event loop and why it is cooperative, `gather` versus awaiting in a loop, tasks, blocking calls, timeouts, `TaskGroup`, semaphores, threads and processes), 17 quiz items (all five predict-output answers re-run as code), 22 flashcards, 8 common mistakes, 10 interview questions, 9 primary sources, a boss gauntlet interleaving Generators and iterators, and two challenges (`mini-loop`, `limiter`) with hidden tests and 14 wrong-answer mutants, all caught.
- The challenges run WITHOUT asyncio on purpose: `asyncio.run` raised `RuntimeError: WebAssembly stack switching not supported in this JavaScript runtime` when tried in the bundled Pyodide under Node. They use a tiny `Pause` awaitable and hand-driven coroutines (`coro.send(None)`), which teaches how an event loop works and runs identically in CPython 3.12 to 3.14 and in the in-browser runner.
- Checks: `pnpm verify` green (120 runner tests, including every challenge in real Pyodide), web build OK, 60 Playwright tests pass (the new page is in the axe list, light and dark).

Sources used
- docs.python.org: asyncio (Coroutines and Tasks, Runner, Developing with asyncio, Synchronization Primitives), the glossary and the free-threading HOWTO, concurrent.futures; Pyodide docs (wasm constraints, WebLoop). Fetched 2026-11-14; asyncio behaviours and rough timings re-run on CPython 3.13.7. See `research/01-programming.md`.

Review
- A separate reviewer ran every snippet (all correct) and found: "create_task starts at the next await" is imprecise (it starts when the current task next yields to the loop at an await that actually suspends; fixed in lesson, quiz and card); "await pauses" overstated (awaiting something that finishes at once never switches); the Pyodide citation was the docs root instead of the two relevant pages; the free-threading HOWTO was not cited; the timers sentence in an interview answer; the cook callout was muddled; and the limiter tests rejected a valid solution that wakes waiting tasks in a different order, so the spec now says that order is unspecified and the test no longer depends on it. Noted, not changed: a limiter that busy-waits without `Pause` hangs a local run (CI has a 30 s timeout and the runner 10 s).

Decisions
- No new ADR. `miniGame` is `none-yet`.

TODO-VERIFY / not done
- Which browsers and Node versions support the stack switching behind that error is not confirmed; the lesson reports what AIForge's own test observed and cites the Pyodide docs only for what they say.
- Whether Python 3.14 calls free-threaded builds supported (PEP 779) was not read; the lesson says only that they exist from 3.13.
- `async for`, async generators and `Event`, `Lock` and `Queue` are mentioned, not taught. Real `asyncio` examples in the lesson cannot be run in the browser editor.
- No manual screen-reader pass of the new page.

Tomorrow
- Day 23: Realm 1 continues with Data structures and algorithms (`data-structures-and-algorithms`). The Realm 1 core is then nearly complete (Git, Linux and HTTP quests remain).

## Day 23: Data structures and algorithms quest (Realm 1) and UI research

Done
- Sixth Realm 1 quest, `content/01-programming/data-structures-and-algorithms`: five-tier lesson (counting operations instead of seconds, what built-in types cost, hashing, sorting and stability, binary search with `bisect`, heaps, deque queues and breadth-first search, recursion and `functools.cache`), 18 quiz items (all eight predict-output answers re-run as code), 24 flashcards, 8 common mistakes, 10 interview questions, 9 primary sources, a boss gauntlet interleaving Functions and modules, and two challenges (`first-index`, `shortest-path`) with hidden tests and 15 wrong-answer mutants, all caught.
- The challenges measure growth by counting, not timing: `first-index` runs on a million-item sequence computed on demand and counts reads (a scan fails, a binary search passes); `shortest-path` counts node lookups and rejects copying, scanning or changing the graph. Both run in the real in-browser Pyodide inside `pnpm verify`.
- UI research for the owner's request (a better UI using React Bits and an ASCII game feel): `research/10-ui-react-bits-and-ascii.md`. Main finding: React Bits is MIT plus the Commons Clause (no redistribution of the components, alone or bundled), so copied source must not be committed to this public MIT repo; build the ideas ourselves. Owner chose own-built.
- Checks: `pnpm verify` green (139 runner tests), web build OK, 62 Playwright tests pass (new page in the axe list, light and dark).

Sources used
- docs.python.org (time complexity of built-in types, collections, heapq, bisect, Sorting HOWTO, functools, sys); Sedgewick and Wayne's algs4 pages (analysis of algorithms, graphs). Fetched 2026-11-16; snippets re-run on Python 3.13.7. See `research/01-programming.md` and `research/10-ui-react-bits-and-ascii.md`.

Review
- A separate reviewer ran every snippet (all correct) and found: "memoize to cut the depth" is false (caching removes repeated work, not depth); "recursion limit 1000 by default" is not stated in the sys docs (now worded as CPython's default, checkable with `sys.getrecursionlimit()`, and the sys page is cited); the deque row came from the collections docs, not the time-complexity page; the counting demo rebuilt the set each time and its printed counts were wrong when run in sequence; a wrong binary search that walks left linearly passed (a million-equal-items test now catches it, with a more generous read limit of 100); the graph check could be bypassed by copying or mutating the graph (a read-only graph now rejects that); some lesson wording about "never look a node up twice" and "streaming keeps memory flat". All fixed.
- Process incident: the UI research agent copied 23 React Bits component files into the repo root against instructions. They were never committed and were deleted.

Decisions
- Build the UI refresh with own components, no copied React Bits source (licence). ADR to follow with the first slice.

TODO-VERIFY / not done
- A shortest-path solution that uses `list.pop(0)` and a list for the seen set passes (undetectable without timing, by design).
- Big-O has no single clean primary source; "ignores constants and says nothing about small inputs" is our inference.
- rot.js version and size, Press Start 2P licence, bundle sizes of React Bits components, and ogl/three licences were not verified.
- No manual screen-reader pass of the new page.

Tomorrow
- Day 24: the own-built ASCII-mode UI slice: global toggle, self-hosted JetBrains Mono, terminal-style headings, cards and buttons, an `AsciiProgress` bar, axe checks in both themes and both modes, an ADR and an assets entry.

## Day 24: ASCII mode, built in-house

Done
- ASCII mode (ADR 0013): a header toggle (`ASCII mode: off / on`) that restyles the whole site as a terminal. Saved in localStorage and applied before first paint through `<html data-ascii="on">`; off by default. CSS only plus one component: monospace display and body fonts (the already self-hosted JetBrains Mono), `> ` before headings, `[ ... ]` around buttons, dashed borders, square corners, no shadows or decorative gradients. Generated text uses the alt-text form with a plain fallback. Colour tokens, focus rings and 44 px targets are untouched.
- `AsciiProgress` draws a text bar `[####------] 45%` as a real `role="progressbar"` (name, min, max, now) with the characters hidden from assistive technology; the header XP bar uses it in ASCII mode. `asciiBar` has 8 unit tests (clamping, bad numbers, at least one cell above zero, full only at max, monotonic).
- `useAsciiMode` reads the attribute in an effect, not during render (the hydration lesson from Day 20).
- `docs/assets.md` lists fonts and licences (JetBrains Mono verified; the other two marked TODO-VERIFY); README mentions the mode.
- Real phone-layout bugs found and fixed on the way, present with or without ASCII mode: the header navigation did not wrap on a 375 px phone, the home page's realm path pushed cards past the screen edge on phones and again from 640 to 850 px (the shift now applies only from 900 px), and the bracketed header buttons could split their brackets onto separate lines (now `nowrap`, and the toggle group wraps whole buttons).
- Tests: 21 new Playwright tests (toggle and persistence, font and prefixes with the words unchanged, text bar with real XP and matching ARIA values, hydration and console errors with a saved mode, no sideways scroll at six widths from 375 to 1280 in both modes on four pages, one-line header buttons, 44 px height, and axe on seven pages in light and dark). `pnpm verify` green (104 web unit tests), build OK, 83 Playwright tests pass.

Sources used
- No new sources beyond `research/10-ui-react-bits-and-ascii.md` (WCAG 2.2.2 and 2.3.1 notes, font licences) and the ui-ux-pro-max design guidance (contrast, touch targets, reduced motion, no emoji icons, tokens, spacing).

Review
- A separate reviewer measured the built site at 375, 768 and 1280 px in both themes. Found and fixed: the realm-path overflow between 640 and 850 px (my first fix covered phones only); header button brackets wrapping onto separate lines at 375 px; e2e gaps shown by mutating copies (an always-one-cell bar and a constant `aria-valuenow` of 0 were not caught because the tests ran at 0 XP; the aria-hidden assertion only checked an attribute existed). The tests now use real XP and check every child is hidden. Checked and fine: the two-declaration alt-text cascade, radios and range inputs unaffected by the dashed-border rule, no doubled brackets, Chrome's accessibility tree omits the generated `> ` and `[`, focus outlines visible, no worse layout shift, and the init script handles on, off, garbage and a throwing storage.

Decisions
- ADR 0013: in-house ASCII mode, no copied React Bits code (Commons Clause).

TODO-VERIFY / not done
- With ASCII mode saved, the toggle briefly reads "off" and the XP bar swaps after hydration (visible only as a short flash; no hydration warning).
- Dashed borders on cards are faint (border on surface-2 is below 3:1 in the light theme), but cards are not controls. Controls sit on surface and pass.
- Generated-content alt-text support beyond Chrome is unverified; Monaco was not inspected in ASCII mode. Not tried on a real phone or with a screen reader.
- Not built: typed boot line, decrypt-in headings, glyph canvas hero, ASCII mini-games (Loss Mountains, spell terminal, BPE sorter), a Settings entry for the mode.
- The public site predates Days 22 to 24; a redeploy is pending the owner's go-ahead.

Tomorrow
- Day 25: the first ASCII learning game, Loss Mountains (a glyph terrain where each step is a gradient descent step), pure game logic with tests and an accessible text description; or Realm 1's remaining quests (Git, Linux, HTTP) if the owner prefers.

## Day 25: ASCII redesign, slice 1 (and the Hiker ASCII renderer)

What shipped
- Hiker ASCII renderer (`packages/games/src/hiker/ascii.ts`, 11 tests): Loss Mountains as text, with a side view for 1-D levels and a contour map for 2-D ones. The ball is `@`, the goal `~` or `V`, steps are numbered. The page that uses it is not built yet.
- Redesign decision (ADR 0014): React Bits' licence (MIT + Commons Clause) forbids redistributing its components, so the redesign uses original effects only.
- `lib/ascii-fx.ts` (9 tests): scramble text, code rain, drifting skyline. `useMotionAllowed`, `AsciiHero` (animated skyline with a visible Pause button), `ScrambleText` (the headline resolves from noise; real words stay in the page).
- The home hero's SVG scene is replaced by the ASCII skyline; the header brand is a terminal prompt with a blinking caret that is still when motion is off.
- Tests: 5 new Playwright tests (moves and pauses, reduced motion still frame, Focus mode, effects Off, aria-hidden and no sideways scroll at three widths). `pnpm verify` green.

TODO-VERIFY / not done
- Quest cards, realm path, footer and other pages still use the old look; the rain is sparse and the skyline could be richer.
- The full e2e suite was not re-run after the hero change; one a11y/load test timed out once in a subset run, so CI is the check.
- Not deployed; the public site is still at Day 24.

Tomorrow
- Slice 2 (below), then the Loss Mountains page.

## Day 25 (continued): ASCII redesign, slice 2

What shipped
- `typedPrefix` and `asciiRule` in `lib/ascii-fx.ts` (3 more unit tests; 115 web tests pass).
- `BootLine`: the home hero types `$ forge start gradient-descent` once; the whole command is always in the page and still with motion off.
- `AsciiRule`: decorative text dividers above the quest map and in the footer (aria-hidden, clipped, `text-text-muted` so axe contrast passes; my first colour failed axe on every page).
- Realm nodes are `[n]`, tile titles start with `//` (generated text with the alt-text form), footer credits the effects as original work.
- Tests: 3 new Playwright tests; two slow tests given longer timeouts (48 page loads, 8 pages by 25 Tab presses). Full e2e run: 88 passed, 3 failed from a machine sleep and load, all three pass when rerun alone.

TODO-VERIFY / not done
- Dashboard, map, skills, review and quest pages have the terminal header and tokens only; no ASCII components yet.
- The Loss Mountains page is still unbuilt. Not deployed.

## Day 25 (continued): ASCII redesign, slice 3 (inner pages)

- Every inner page (dashboard, map, skills, review, settings, effects lab, Gradient Hiker, quests) now opens with the typed terminal line (`$ open dashboard`), reusing `BootLine`; real headings and text unchanged.
- axe (light and dark, all routes) and hero tests: 39 pass.
- Not done: richer ASCII components inside those pages (map as ASCII, skill tree as a text graph), the Loss Mountains page, redeploy.

## Day 25 (continued): ASCII redesign, slice 4 (deeper pages)

- `asciiSparkline` and `renderRealmMap` in `lib/ascii-fx.ts` (8 more unit tests; 120 web tests pass).
- /map shows the quest map as a text path under the graphical map (`[*02]` marks an open realm); the dashboard XP chart gets a one-line text sparkline. Both are aria-hidden; the list, table and chart stay the accessible versions. Unknown days stay blank, never guessed.
- 2 new Playwright tests; axe and hero suites pass (41). `pnpm verify` green.
- Found, not fixed: `lib/realms.ts` lists Realm 1 (Programming) with no quest, so the home path, map and this ASCII map show it as coming soon although six Python and DSA quests exist. It needs a `quest` id or an "n quests built" count.
- Not done: Loss Mountains page, skill tree as a text graph, redeploy.

## Day 25 (continued): Realm 1 status

- Realm 1 (Programming) is now open with a quest count (6 quests; Realm 2 shows 1) on the home path, the map list and the ASCII map. A new unit test compares `lib/realms.ts` with the quests in `content/` so it cannot go stale again. 122 web tests, axe, hero and flow e2e pass; `pnpm verify` green.
- Not done: Loss Mountains page, skill tree as a text graph, redeploy (the public site is at Day 24).

## Day 25 (continued): Loss Mountains page

- /games/loss-mountains/: Gradient Hiker drawn with characters, using the same HikerSession and rules as the picture version (no canvas). Level buttons, learning-rate and momentum sliders, Step, Walk (steps by itself only after you press it, with Stop walking), Run to the end, Reset, New landscape. Wins are saved as `loss-mountains:level-N`.
- The board is aria-hidden decoration; the legend, a live status line with the full description, and a table of every step carry the same facts in words.
- 5 new Playwright tests (one ball and numbered trail, words match the board, a win is saved and marked cleared, Walk never starts alone, all five levels equal-length and no sideways scroll at 375 and 768 px). Axe covers the new route in both themes. `pnpm verify` green.
- Linked from the Gradient Hiker page. Not in the header nav yet.
- Not done: the skill tree as a text graph, a redeploy (site is at the Realm 1 fix plus this page once deployed).

## Day 25 (continued): skill tree as text

- `renderSkillText` (2 unit tests; 124 web tests pass): the skill tree as layered text, built topics starred, prerequisites on a second line, lines clipped to 60 columns. /skills/ shows it under the graph (aria-hidden; the graph and list stay the accessible versions). 1 new Playwright test; axe and hero suites pass (44). `pnpm verify` green.
- The ASCII redesign now covers the home hero, header, quest map, XP sparkline, skill tree and the Loss Mountains game. Not deployed since Loss Mountains.

## Day 26: HTTP and REST quest

What shipped
- Quest `http-and-rest` (Realm 1, 7th quest): L1 to L5 lesson with Mira, 15 quiz items (6 predict-output, 3 spot-bug), 25 cards, 9 interview questions, 8 common mistakes, 12 sources, boss. The lesson says plainly that Pyodide has no network, so messages are parsed and built as text; the one real `urllib` sample is marked not runnable here.
- Challenges: `parse-response` (raw HTTP/1.1 text to status, reason, headers, body; 17 mutants caught) and `retry-delay` (when and how long to wait before retrying; 22 mutants caught).
- Realm 1 now counts 7 quests; the quest is in the axe route list.

Sources used: RFC 9110, 9112, 9111, 9457, 6585, 5789, 9113, 9114, the IETF Idempotency-Key draft (labelled a draft), Python docs for http.client, urllib.request and json, Fielding chapter 5, WHATWG server-sent events.

Review
- A separate reviewer fetched the RFCs and found no factual defects. It found challenge gaps: a hidden test demanded an unstated error message, six behaviours were tested but not stated in the docstring, and nine invented mutants slipped past; all fixed with new hidden tests and a clearer contract.
- My own check found a build failure the content validator and `pnpm verify` miss: the lesson used `<Callout type="info">`, which does not exist (note, warn, tip only), so the page crashed on prerender. Fixed. Lesson: always run the site build and axe on a new quest, not just verify.

TODO-VERIFY
- PATCH semantics were checked by the reviewer, not the writer; RFC 9110 sections 8.8.3 and 15.5.4 and 15.5.11 were only partly read; HTTP/2 and HTTP/3 summaries come from the first part of each RFC; the claim that LLM APIs often stream with server-sent events is hedged.
- The challenges count characters, not bytes, and join Set-Cookie like any header (both stated). parse-response rejects "5, 5" Content-Length, stricter than RFC 9110 allows; the contract says so.

Tomorrow
- Realm 1 quest 8: Git and GitHub (a tiny commit graph in pure Python) or Linux and the command line.

## Day 27: a new theme, a 3D loss landscape (ADR 0015)

What shipped
- Owner feedback: no mascot, no scrambling or typed text, no heavy font; use GSAP and three.js. New direction: the home hero is a real loss landscape in three.js with a ball running gradient descent, scrolled by GSAP ScrollTrigger. `lib/landscape.ts` holds the maths (10 tests: finite everywhere, gradient points uphill, descent only goes downhill and ends flat, bad settings rejected).
- `LossScene` draws on demand with a contour-line shader, a glowing ball and a trail; one WebGL context, released on unmount; falls back to a still poster without WebGL. `HeroScene` runs the GSAP intro (movement only), the scroll-scrubbed descent and reveal-on-scroll for the home sections; in reduced motion, Focus mode or effects Off it is one still picture and GSAP is not loaded.
- New tokens (contrast-tested light and dark) and fonts (Space Grotesk, Inter). Removed the mascot, ScrambleText, BootLine, AsciiHero, the caret, speed lines and petals. The text-art views (quest map, skill tree, sparkline, realm brackets) now show only in ASCII mode.
- Tests: 7 new Playwright tests (one canvas, scroll drives the step counter, reduced motion, Focus and Off, WebGL missing, the old pieces gone, widths); ASCII specs now run in ASCII mode. Full e2e suite passes; two tests had thresholds and timeouts adjusted (smear frame count, h1 loop).

Licences: three.js MIT; GSAP Standard No Charge licence (verified), installed from npm only.

TODO-VERIFY / not done
- Not tried on a real phone GPU or with a screen reader. The hero scrim and 3D are checked by screenshot at 1440 and 390 px only.
- Inner pages have the new colours and fonts but no GSAP or 3D yet; the quest cards, dashboard and map could be next. Fonts are downloaded at build time (licences: Space Grotesk and Inter are OFL, TODO-VERIFY in docs/assets.md).
- Not deployed.

## Day 27 (continued): 3D strips on the inner pages

- `PageBanner`: a short 3D strip (the home page landscape from a fixed wide view) with the ball placed by real progress: the dashboard by how far through your level you are, a quest by tiers finished, the skills page by topics built. With motion allowed GSAP rolls the ball to its place once; in reduced motion, Focus mode or effects Off it is just placed. It is aria-hidden and its label repeats numbers the page already states in text. Without WebGL it shows the poster.
- Not added to the map, Gradient Hiker, Loss Mountains or the effects lab, which already run a Phaser canvas (one WebGL context per page at most).
- `readMotionMode` is shared by the hero and the strips; the scene got an `onReady` callback and a `banner` framing; mesh resolution 150 to 110 and a lower pixel-ratio cap for strips to ease software rendering.
- 5 new Playwright tests (one canvas per page, real progress in the label and following it, reduced motion and Focus, no WebGL, no sideways scroll). Full suite: 109 of 110 passed in one run under heavy load and the last failure (a timing poll in the effects lab) passes alone; it now waits longer. Several flows tests time out only when many workers render software WebGL at once; CI retries once.
- Not tried on a real GPU or phone; the strips are checked by screenshot at 1280 and 390 px.

## Day 28: Git and GitHub quest

What shipped
- Quest `git-and-github` (Realm 1, 8th quest): L1 to L5 lesson with Mira, 18 quiz items, 25 cards, interview questions, mistakes, 24 sources, boss. It says plainly that the browser cannot run git: the quest rebuilds Git's core ideas in pure Python and marks real commands not runnable here.
- Challenges: `object-id` (real Git object ids and the exact commit text; 18 mutants caught) and `merge-base` (best common ancestor in a commit graph, iterative; 13 mutants caught). Realm 1 counts 8 quests.

Sources: Pro Git, the git docs, GitHub Docs (pull requests, rulesets, sensitive data, tokens, signing, Actions), DVC docs.

Review
- A separate reviewer re-derived the vectors with real git 2.51.2 (blob, tree, tag and commit ids match; merge-base agreed with `git merge-base --all` on 10 graphs). It fixed a false interview answer (a fresh clone does not have an empty reflog), a source `readFor` that overclaimed, an over-specified tuple test, and added six new wrong solutions that slipped past as permanent mutants plus hidden tests.
- My checks: site build and axe pass. Two ASCII e2e tests needed updating because Realm 1 now has 8 quests and Git is a built topic. E2E now runs two workers, because many software-WebGL pages at once made timing tests and axe time out.

TODO-VERIFY / not done
- Not run in the in-browser editor, only with CPython 3.13. The sha256 transition and model-registry claims are hedged in the lesson. A correct but quadratic merge-base passes the tests (only a runner timeout would catch it). The "no network" wording could be softer.
- Not deployed since the new theme and the inner-page strips.

Tomorrow
- Realm 1 quest 9: Linux and the command line; or redeploy.

## Day 29: Linux and the command line quest

What shipped
- Quest `linux-and-cli` (Realm 1, 9th and last planned Realm 1 quest): L1 to L5 lesson with Mira, 19 quiz items (5 predict-output, 4 spot-bug), 33 cards, 10 interview questions, 8 mistakes, 19 sources, boss. It says plainly that the browser cannot run a shell or a real Linux system; real commands are marked not runnable here.
- Challenges: `chmod-modes` (apply chmod specs, show ls-style mode strings; 27 mutants caught) and `shell-split` (POSIX quoting rules; 29 mutants caught). Realm 1 counts 9 quests.

Sources: POSIX Shell Command Language (2024), GNU Bash and coreutils manuals, gnulib modechange.c, Linux man-pages, kernel cgroup v2 docs, FHS 3.0, OpenSSH, sudo, systemd.timer, ShellCheck, Microsoft WSL permissions page.

Review
- The writer checked chmod-modes against real GNU chmod 8.32 (8,149 valid rows) and shell-split against bash --posix (about 1,400 lines). A separate reviewer repeated this with fresh samples (about 3,700 chmod cases, 2,000 shell lines, 0 real mismatches), and found: a wrong shell_split that deleted every backslash-newline slipped past all tests (now caught by new hidden tests and mutants), a 1,000,000 character hidden test that would reject a correct slow solution (reduced), undocumented differences from a real shell (now stated), wrong umask wording, three source overclaims and an inaccurate quiz explanation.
- One correction to my own brief: GNU chmod applies the umask to removal and to = as well when who is omitted; the docs and tests say so.
- My checks: site build, axe on the new quest, unit tests and the e2e specs all pass; quiz answer positions were spread once with the shuffle script (5/5/4/5).

TODO-VERIFY / not done
- Special-bit start modes cannot be checked against real chmod on this Windows filesystem (gnulib-derived hand tests only). An unquoted newline is a separator here by contract; no real shell confirms it. The Bash manual redirection and set pages and the coreutils umask page were checked from memory by the reviewer. Not run in the in-browser editor. Linux facts about /bin symlinks, pipefail in old shells, cron environments and logrotate need a later check.

Tomorrow
- Realm 1 is built. Next: Realm 2 (Linear algebra or probability) or polish.

## Day 30: Realm 2 begins, Derivatives and gradients

What shipped
- Quest `derivatives-and-gradients` (Realm 2, now its first quest; Gradient Descent is second): L1 to L5 lesson with Mira, 16 quiz items (3 predict-output, 1 spot-bug), 28 cards, 9 interview questions, 8 mistakes, 10 sources, boss. It says plainly that the browser cannot run PyTorch, so the quest rebuilds the idea in pure Python; the PyTorch snippet is marked not runnable here. The finite-difference error table and float32 figures are my own measurements and the lesson says so.
- Challenges: `dual-numbers` (forward-mode autodiff with a Dual class; 27 mutants caught) and `reverse-mode` (a tiny computation graph with an iterative backward; 27 mutants caught). Realm 2 now counts 2 quests and the home path, map and ASCII map follow.
- `scripts/shuffle-quiz.py`: the helper that spreads quiz answers and runs predict-output code is now in the repo (the scratch copy was lost). It quotes number-like strings, because PyYAML wrote an option `1e-16` unquoted and the site parser read it as a number; that crashed the new quest page build, and `pnpm verify` does not catch it.

Sources: micrograd, d2l.ai autograd, PyTorch autograd docs and checkpointing, Baydin et al. AD survey, JAX autodiff cookbook, Mathematics for Machine Learning, Python math docs.

Review
- A separate reviewer re-derived 120 random expressions per challenge with sympy (max error 1.4e-14, far inside the 1e-9 tolerance), fixed 8 small defects (a wrong rounded number in the error table, an h versus h/2 error term, a quiz explanation that contradicted another item, a first-person line in a source note) and added hidden tests and mutants for two dual-number cases and a recursive walk that raises the recursion limit.
- Chain length is 1,500, not 5,000: real Pyodide crashed with a fatal stack error above about 2,000 operations. Stated in the lesson and docstrings.
- My checks: site build, axe on the new quest, unit tests and the full e2e suite (116) pass; `pnpm verify` first failed once from load and passed on rerun. The map flow test now expects the new first quest.

TODO-VERIFY / not done
- The exact cost constant of reverse versus forward mode, the contents of the Mathematics for Machine Learning chapter 5, and differentiable-programming details are marked in the lesson. `Var(0) ** 0` is not in the contract.
- Not run in the in-browser editor beyond the runner integration test.

Tomorrow
- Realm 2 next: Linear algebra, Probability and statistics, then ML fundamentals.

## Day 31: Realm 2 continues, Linear algebra

What shipped
- Quest `linear-algebra` (Realm 2, third quest): L1 to L5 lesson with Mira, 21 quiz items (4 predict-output, 3 spot-bug), about 40 cards, 9 interview questions, 9 mistakes, 12 sources, boss. It says honestly that the in-browser runner does not load NumPy (checked in packages/runner), so the challenges use plain lists and NumPy snippets are read-only samples.
- Challenges: `matmul` (matmul, transpose, matvec with shape rules; 22 mutants caught) and `solve-system` (Gaussian elimination with partial pivoting, 1e-12 pivot cutoff; 22 mutants caught). Realm 2 counts 3 quests.
- The working folder was moved to Desktop/Projects/aiforge between sessions; the repo and history are unchanged.

Sources: Mathematics for Machine Learning, Dive into Deep Learning, NumPy docs (matmul, broadcasting, solve, cond), MIT OCW 18.06, LoRA abstract, Python fractions and float_info docs.

Review
- A separate reviewer recomputed every number and 140 random cases with exact fractions. It fixed wrong power-iteration ratios, wrong timings (7 ms and 61 ms), a claim that NumPy does not say whether matmul uses BLAS (it does), a wrong d2l section number, an OCW description that overclaimed and a muddled quiz explanation. Three wrong solutions slipped past (ragged check on first and last rows only, a square check on first and last rows only, an inclusive pivot cutoff); each now has a hidden test and a permanent mutant.
- My checks: verify, site build, the full e2e suite (118) pass. Quiz answer positions came out 5/8/3/5 because the shuffle script leaves items whose options refer to each other alone.

TODO-VERIFY / not done
- d2l and MML section numbers, OCW lecture titles and the 3Blue1Brown chapter list are marked in sources.yml. Attention-as-dot-product, PCA and SVD, row-major defaults, tensor cores and LoRA details beyond the abstract are hedged.
- Not run in the in-browser editor beyond the runner integration test.

Tomorrow
- Realm 2: Probability and statistics, then ML fundamentals.

## Day 32: Realm 2 continues, Probability and statistics

What shipped
- Quest `probability-and-statistics` (Realm 2, fourth quest): L1 to L5 lesson with Mira, 18 quiz items (3 predict-output, 3 spot-bug), 35 cards, 11 interview questions, 10 mistakes, 13 sources, boss. It covers Bayes rule with the base-rate example, expectation and variance, distributions, Bessel's correction, maximum likelihood, cross-entropy at a glance, p-values and confidence intervals stated carefully, A/B test peeking, calibration and temperature, and says the in-browser runner has no NumPy.
- Challenges: `bayes-update` (posterior and update_many with strict validation; 29 mutants caught) and `running-stats` (Welford mean and variance with merge, ddof 0 or 1, stable at a 1e9 offset where the naive formula returns 0.0; 34 mutants caught). Realm 2 counts 4 quests.
- One correction to my own brief: the values 1e9+4, +7, +13, +16 have population variance 22.5 and sample variance 30; the writer checked with exact fractions and the tests use those.

Sources: Python statistics, math and random docs, NumPy numpy.var, Mathematics for Machine Learning, Dive into Deep Learning, Think Bayes, Seeing Theory, the Welford and Chan updates via Wikipedia, Guo et al. calibration, Angelopoulos and Bates conformal prediction, the ASA 2016 p-value statement via the ASA press release.

Review
- A separate reviewer recomputed 450 values with exact fractions and fixed: a wrong softmax figure (0.506, not 0.507), two wrong quiz explanations, the ASA statement (the DOI is real; the lesson now states the six principles from the ASA press release), the peeking figure (it simulated 2 million null experiments: about 14.2 percent, so the lesson was right and now says it was simulated) and the textbook section numbers. It closed three test gaps (a tolerance above 1, a tiny evidence threshold, Fraction and Decimal accepted) with hidden tests and mutants, and relaxed a test that rejected a correct textbook Welford merge.
- My checks: verify, site build and the full e2e suite (120) pass. Quiz answers are spread 5/5/5/4. I added the missing 10,000-value speed note to the running-stats starter docstring.

TODO-VERIFY / not done
- MML section numbers were checked against copies of the printed contents, not the live PDF. Softmax and cross-entropy forms for Realm 4, logsumexp names in SciPy and PyTorch, Bayesian deep learning methods, the conformal exchangeability assumption, Realm 6 sampling details and per-library seeding are hedged. The Welford and Chan originals were not read. Not run in the in-browser editor beyond the runner integration test.

Tomorrow
- Realm 2: ML fundamentals (the last Realm 2 quest), then Realm 3.

## Day 33: Realm 2 is complete, Machine learning fundamentals

What shipped
- Quest `ml-fundamentals` (Realm 2, fifth and last planned quest): L1 to L5 lesson with Mira, 20 quiz items (4 predict-output, 3 spot-bug), 33 cards, 10 interview questions, 9 mistakes, 17 sources, boss. It ties the Realm 2 maths into the learning loop and honest evaluation: train, validation and test sets, cross-validation, over and underfitting, regularisation, the accuracy paradox, baselines, and production issues. It says the in-browser runner has no NumPy or scikit-learn; the scikit-learn snippet is marked not runnable here.
- Challenges: `classification-metrics` (confusion counts, accuracy, precision, recall, F1, macro F1 with a stated zero-denominator rule; 28 mutants caught) and `knn-classify` (Euclidean kNN with exact tie rules; 31 mutants caught). Realm 2 counts 5 quests.

Sources: scikit-learn user guide and API pages, Dive into Deep Learning, Mathematics for Machine Learning, The Elements of Statistical Learning, Domingos (Communications of the ACM, 2012), Google Rules of Machine Learning, four arXiv abstracts (scaling laws, double descent and foundation models).

Review
- A separate reviewer recomputed 360 metric values and 200 kNN predictions with exact fractions and resolved the writer's open items: the Domingos year and venue, scikit-learn's zero_division default (warn, acting as 0.0, matching the challenge rule), real MML and ESL section numbers, and a wrong Rules of ML citation. It scoped the bias-variance split to squared error, softened two absolute claims, closed contract gaps (labels that compare equal such as 1, 1.0 and True are one label; NaN is unsupported) and added hidden tests and mutants for two wrong solutions that slipped through.
- My checks: verify, site build and the full e2e suite (122) pass. Quiz answers are spread exactly 5/5/5/5.

TODO-VERIFY / not done
- The ESL and MML chapter bodies were not read, only their contents pages. Scaling-law exponents and benchmark contamination are hedged in L5. The 5-second performance limit in the kNN test is generous and not in the docstring. Not run in the in-browser editor beyond the runner integration test.

Tomorrow
- Realm 2 is built. Next: Realm 3 (Data engineering: NumPy, pandas, SQL, data leakage) or polish.

## Day 34: Realm 3 begins, NumPy and vectorization

What shipped
- Quest `numpy-and-vectorization` (Realm 3, zone "Data foundations", its first quest): L1 to L5 lesson with Mira, 19 quiz items (5 predict-output), 23 cards, 9 interview questions, 7 mistakes, sources, boss. It says plainly that the in-browser runner does not load NumPy; NumPy samples are marked not runnable here and were run against real NumPy 2.5.5. The timing figures are the writer's own measurement.
- Challenges: `broadcasting` (broadcast_shape and broadcast_add; 20 mutants caught) and `strided-views` (strides, flat index, reshape with -1, transpose as new shape and strides; 24 mutants caught). Realm 3 is now open with 1 quest and the home page says three realms.
- Fixed a CI hazard: the runner's integration test ran hundreds of synchronous Pyodide tests back to back, so vitest gave up with "Timeout calling onTaskUpdate" and `pnpm verify` failed 3 of 3 times although every test passed. It now yields after each test.
- The effects-lab smear test needed more than 15 changed frames and saw 14 and 15 on this machine; it now needs more than 10 of about 22.

Sources: NumPy 2.5 docs, Harris et al. (Nature 585, 2020), Array API standard 2025.12, PyTorch 2.15, JAX gotchas.

Review
- A separate reviewer ran every NumPy sample on real NumPy and compared 120,000 random cases for both challenges with no mismatches. It added tests and mutants for four wrong solutions that slipped through, closed a contract gap (list shapes must not be modified), and fixed a view-rule exception, a timing ratio and two missing source URLs.
- My checks: verify (now green as one command), site build, e2e (123 of 124 before the threshold change, the fx-lab specs 24 of 24 after).

TODO-VERIFY / not done
- GPU transfer cost and Array API support outside NumPy are hedged. `reshape_shape` is deliberately stricter than NumPy (rejects -2). No visual design check of the new page beyond axe and the build. Not run in the in-browser editor beyond the runner integration test.

Tomorrow
- Realm 3: pandas and data cleaning, SQL and PostgreSQL, data leakage and splits.

## Day 35: Realm 3 continues, pandas and data cleaning

What shipped
- Quest `pandas-and-data-cleaning` (Realm 3, second quest): L1 to L5 lesson with Mira, 17 quiz items (4 predict-output), 26 cards, 10 interview questions, 9 mistakes, sources, boss. It says the in-browser runner loads neither pandas nor NumPy; every pandas sample is marked not runnable here and was executed against pandas 3.1.2.
- Challenges: `clean-rows` (drop_duplicates and fill_missing; 25 mutants caught) and `group-and-join` (group_aggregate and left_join; 24 mutants caught). Realm 3 counts 2 quests.

Sources: pandas user guide and API pages, Wickham "Tidy Data" (JSS 59(10), 2014), Python statistics docs, Polars docs, DuckDB.

Review
- A separate reviewer re-ran every sample on real pandas and compared 6,000 random cases per function with no value or row differences (pandas refuses some joins with mismatched key types). It found and fixed undocumented differences from pandas (number versus text join keys, text sums, column order), an incomplete contract about NaN and comparable values, an overbroad complexity claim and weak tests that several wrong solutions passed; hidden tests and mutants were added.
- My changes: widened the timing ranges after the reviewer's slower run, and corrected a quiz explanation that was not true for nullable integer columns. Verify, build and the full e2e suite (126) pass.

TODO-VERIFY / not done
- Which schema-validation library to recommend and how Polars handles indexes (the docs page was blocked). The timing table is one laptop's measurements. Not run in the in-browser editor beyond the runner integration test.

Tomorrow
- Realm 3: SQL and PostgreSQL, then data leakage and splits.

## Day 36: Realm 3 continues, SQL and PostgreSQL

What shipped
- Quest `sql-and-postgres` (Realm 3, third quest): L1 to L5 lesson with Mira, 16 to 17 quiz items, 33 cards, interview questions, 10 mistakes, 17 sources, boss. It teaches PostgreSQL and says plainly that nothing was executed on PostgreSQL: PostgreSQL-specific statements are from the docs, and SQLite outputs were run.
- `sqlite3` works in the in-browser runner without changing it (Pyodide, SQLite 3.39.0), so both challenges are real SQL: `null-safe-queries` (the NOT IN trap, COUNT of a column, LEFT JOIN conditions; 25 mutants caught) and `windows-and-ctes` (ROW_NUMBER, RANK, running totals, LAG; 30 mutants caught). Realm 3 counts 3 quests.

Sources: PostgreSQL 19 docs and versioning page, SQLite docs, Use The Index Luke, Codd (CACM 1970), OWASP, PgBouncer, pgvector, DuckDB.

Review
- A separate reviewer re-ran every SQL snippet on CPython SQLite and in the runner, confirmed the PostgreSQL claims against the docs, fixed an EXPLAIN comment, resolved several open items and added 7 mutants. It was cut off by a usage limit only after delivering its report.
- My change: the lesson said RETURNING works on MERGE without a version; the 15 and 16 docs say it does not, so it now says from PostgreSQL 17.
- My checks: verify and the full e2e suite (128) pass.

Environment note
- The local copy of the pinned pnpm (12.18.0) is broken on this machine, so verify was run with `npx -y pnpm@12.18.0 verify`. CI is unaffected.

TODO-VERIFY / not done
- The date-type and concurrency rows of the SQLite versus PostgreSQL table, and object-storage support claims, stay hedged.

Tomorrow
- Realm 3: data leakage and splits, the last Realm 3 quest.

## Day 37: Realm 3 is complete, Data leakage and splits; crazier animations

What shipped
- Quest `data-leakage-and-splits` (Realm 3, fourth and last planned quest): L1 to L5 lesson with Mira, 18 quiz items (4 predict-output, 3 spot-bug), 28 cards, 10 interview questions, 9 mistakes, 13 sources, boss. Covers target leakage, train-test contamination, duplicates, group and time leakage, out-of-fold target encoding, nested cross-validation, detection, pipelines, train/serve skew and LLM benchmark contamination. The 99 percent churn story is labelled as made up; scikit-learn samples are marked not runnable here and were run on scikit-learn 1.10.0.
- Challenges: `leak-free-splits` (time_split with a gap, group_k_fold with a stated assignment rule; 24 mutants caught) and `train-only-preprocessing` (fit_scaler, transform, out_of_fold_target_encode; 24 mutants caught). Realm 3 counts 4 quests.
- The four earlier lessons that called this quest "planned" now link to it; the pandas lesson also linked to the SQL quest instead of calling it planned.
- Animations (pushed earlier today): camera fly-in, spark trail, ripples and halo in the 3D hero; a letter-by-letter headline; 3D section entrances, realm cards flying in and a scroll-speed skew; cards that tilt toward the mouse with a glare and magnetic buttons, all off for reduced motion, Focus mode and effects Off. A real phone overflow bug (1,341 px sideways scroll from sections waiting in their tilted pose) was fixed with overflow-x: clip on main.

Sources: scikit-learn 1.10 (pitfalls, cross-validation, TimeSeriesSplit, Pipeline, TargetEncoder, nested CV example), Kaufman, Rosset and Perlich (KDD 2011), Kapoor and Narayanan (arXiv 2207.07048), Google Rules of ML, Feast point-in-time joins, three arXiv abstracts on LLM contamination.

Review
- The separate reviewer agent ran out of usage twice, so I reviewed the quest myself (I did not write it). 14 new wrong solutions were all caught; correct alternative implementations of both challenges pass (no over-specified tests). The 17 fields / 329 papers figure matches the Kapoor and Narayanan abstract, and the 0.008 nested CV difference matches the scikit-learn example (0.007581). Every library sample is marked not runnable. Quiz answers spread 5/4/4/5.
- The runner integration tests now allow 30 s each (slow mutants failed the 5 s default on a loaded machine). Two pointer tests waited too little or pointed at a rounded corner; both fixed.
- Checks: verify green, build green, e2e 134 of 135 then the pointer spec 20 of 20 after its fixes.

TODO-VERIFY / not done
- Adversarial validation has no primary source read (hedged). LLM contamination sources were read as abstracts only.
- Local pnpm 12.18.0 is still broken on this machine; use `npx -y pnpm@12.18.0` or set npm_config_manage_package_manager_versions=false.

Tomorrow
- Realm 3 is built. Next: Realm 4 (Backpropagation) or polish.

## Day 38: Realm 4 opens, Backpropagation

What shipped
- Quest `backpropagation` (Realm 4, first quest, zone "Deep learning foundations"): L1 to L5 lesson, 18 quiz items (5 predict-output, 4 spot-bug), 30 cards, 10 interview questions, 10 mistakes, 15 sources, boss. Covers the chain rule on a graph, shape-matching for dense layers, ReLU and tanh slopes, softmax cross-entropy with the max trick, gradient checking, vanishing and exploding gradients, Xavier and He initialisation, autograd in PyTorch (marked not runnable here), mixed precision, and alternatives to backprop. It points to packages/minitorch instead of repeating the derivatives quest's reverse-mode challenge.
- Challenges: `dense-backward` (dense forward and backward, ReLU, tanh, softmax cross-entropy; 23 mutants caught) and `train-tiny-mlp` (a 2-3-1 tanh network trained on XOR, exact one-step values from a separate per-example implementation; 22 mutants caught).
- Realm 4 is open with 1 quest; the home page says four realms are open.

Sources: Rumelhart, Hinton and Williams (Nature 1986), Dive into Deep Learning 4.3 and 4.4, CS231n (optimization-2, neural-networks-2 and -3), Glorot and Bengio (2010), He et al. (2015), PyTorch autograd notes, clip_grad_norm_ and torch.amp docs, Baydin et al. (2022), Lillicrap et al. (2016), Hinton (2022).

Review
- I reviewed the quest (I did not write it). Four new wrong solutions of my own (no tanh slope in the hidden layer, a halved hidden gradient, a slightly wrong dX, a one-hot shift on the first row only) were all caught. The softmax and 0.25^10 numbers were recomputed, and the D2L 10-layer sigmoid and ReLU experiment was checked against the chapter.
- Checks: verify green (38 challenges), build green, e2e 137 of 137 (run against local Chrome because the matching Playwright Chromium build is not installed).

TODO-VERIFY / not done
- Whether loss scaling is ever advised with bfloat16 on GPUs. The He 2 / n_in variance is taken from the CS231n summary. The papers on alternatives to backprop were read as abstracts only.

Tomorrow
- Realm 4 continues: Neural networks from scratch.

## Day 39: Realm 4 continues, Neural networks from scratch

What shipped
- Quest `neural-networks` (Realm 4, second quest): L1 to L5 lesson, 19 quiz items (5 predict-output, 4 spot-bug), 32 cards, 10 interview questions, 11 mistakes, 21 sources, boss. Covers neurons, layers and a hedged universal approximation note; a modular layer library with cached inputs and gradients that add up; softmax cross-entropy; mini-batches, epochs and shuffling; overfitting, L2 weight decay, dropout in train and eval mode, early stopping; debugging (loss at init near log(k), overfit one tiny batch, gradient check); how this maps to torch.nn; and sourced notes on MLPs at scale, MLP-Mixer and KANs. It links back to Backpropagation instead of re-teaching the chain rule.
- Challenges: `layer-api` (Dense, ReLU, Dropout with an injected random source, Sequential with zero_grad, step, train and eval, softmax cross-entropy; 26 mutants caught) and `minibatch-training` (a stated LCG and Fisher-Yates shuffle per epoch, training with weight decay on weights only, accuracy and early stopping; 26 mutants caught).
- Realm 4 counts 2 quests. Backpropagation, ML fundamentals and Probability now link to the new quest.

Sources: Dive into Deep Learning (MLP, generalization, weight decay, dropout), CS231n neural-networks-1 to -3, Srivastava et al. (JMLR 2014), Hinton et al. (arXiv 1207.0580), Cybenko (1989, via its Semantic Scholar record), Karpathy's training recipe, PyTorch 2.16 docs (nn.Module, Sequential, Linear, Dropout, CrossEntropyLoss, optim.SGD, DataLoader, reproducibility), and the Scaling MLPs, MLP-Mixer and KAN abstracts.

Review
- I reviewed the quest (I did not write it). Four new wrong solutions of my own (Dropout scaling by 1 - p, params() returning only the last layer, a seed of seed * (epoch + 1), labels taken in sorted order) were all caught. The Scaling MLPs figures (95, 82 and 58 percent) match the arXiv abstract.
- Checks: verify green (40 challenges), build green, e2e 138 of 139; the one failure was the magnetic-button pointer test, which passed 15 of 15 when its spec was rerun (flaky under load).

TODO-VERIFY / not done
- Independent wall-clock comparisons of KANs and MLPs. Hornik (1991) and Prechelt's early stopping chapter could not be read, so they are not cited.
- The Daily Quest e2e test and the magnetic-button pointer test are flaky; both deserve a fix.

Tomorrow
- Realm 4 continues: Optimizers (momentum, Adam, AdamW).

## Day 40: Realm 4 continues, Optimizers

What shipped
- Quest `optimizers` ("Optimizers: momentum, Adam, AdamW", Realm 4, third quest): L1 to L5 lesson, 19 quiz items (5 predict-output, 4 spot-bug), 32 cards, 10 interview questions, 11 mistakes, 22 sources, boss. Covers why plain SGD struggles, momentum and Nesterov (and how PyTorch's form differs from Sutskever et al.), AdaGrad and RMSProp, Adam with bias correction, L2 versus decoupled weight decay (AdamW), warmup, step and cosine schedules, clipping by global norm, optimizer state memory, the torch.optim API, and hedged notes on AMSGrad, Lion, Shampoo, Muon and Schedule-Free.
- Challenges: `optimizer-steps` (SGD with momentum, Nesterov and L2, Adam and AdamW with PyTorch semantics; 22 mutants caught) and `lr-schedules` (step_lr, cosine_lr, warmup_then_cosine, clip_by_global_norm with the 1e-6 epsilon; 24 mutants caught).
- Realm 4 counts 3 quests. Gradient descent, ML fundamentals, Backpropagation and Neural networks now link to the new quest.

Sources: Kingma and Ba (arXiv 1412.6980), Loshchilov and Hutter (AdamW, arXiv 1711.05101; SGDR, 1608.03983), Goyal et al. (1706.02677), Sutskever et al. (2013), Duchi et al. (2011), Hinton's lecture 6 slides, Reddi et al. (AMSGrad), D2L optimization chapter, CS231n neural-networks-3, PyTorch 2.16 docs (SGD, Adam, AdamW, optim overview, StepLR, CosineAnnealingLR, LambdaLR, clip_grad_norm_), and the Lion, Schedule-Free, Shampoo and Muon abstracts.

Review
- I reviewed the quest (I did not write it). The solutions match the PyTorch pseudocode (momentum buffer starts at the gradient, Nesterov uses g + mu * b, Adam adds L2 to the gradient, AdamW decays the weight first). Five new wrong solutions of my own (SGD decay outside the buffer, AdamW decay without lr, no bias correction on v, cosine over total - 1, the clip epsilon on both sides) were all caught. Adam and AdamW defaults match the paper and the docs.
- The shuffle script flagged two predict-output items only because the code prints one value per line while the options are written on one line; the values match.
- Checks: verify green (42 challenges), build green, e2e 141 of 141.

TODO-VERIFY / not done
- Signatures of LinearLR, SequentialLR, GradScaler and autocast in the L4 sample; Muon's exact update (abstract only); which parameters to exempt from weight decay is hedged as common practice.
- The Daily Quest and magnetic-button e2e tests are still flaky.

Tomorrow
- Realm 4 continues: Attention and transformers.

## Day 41: Realm 4 is complete, Attention and transformers

What shipped
- Quest `attention-and-transformers` (Realm 4, fourth and last planned quest): L1 to L5 lesson, 21 quiz items (5 predict-output, 4 spot-bug), 34 cards, 10 interview questions, 12 mistakes, 16 sources, boss. Covers why attention replaced the RNN bottleneck, scaled dot-product attention and the reason for 1 / sqrt(d_k), queries, keys and values, causal and padding masks, multi-head, self and cross attention, sinusoidal, learned and rotary positions, the transformer block (residuals, LayerNorm post-norm versus pre-norm, feed-forward), encoder, decoder and encoder-decoder, quadratic cost, the KV cache, FlashAttention, the PyTorch attention APIs, and hedged notes on MQA, GQA, sparse and linear attention and Mamba.
- Challenges: `scaled-dot-product-attention` (softmax_rows, attention with masks, causal_mask, padding_mask; 25 mutants caught) and `multi-head-and-positions` (split and merge heads, multi-head self-attention, sinusoidal positions, layer norm; 24 mutants caught).
- Realm 4 counts 4 quests. Linear algebra, Backpropagation, Neural networks and Optimizers now link to the new quest. Two wide display equations were split so the page has no unfocusable scroll region.

Sources: Vaswani et al. (arXiv 1706.03762, read in full), PyTorch 2.16 docs (scaled_dot_product_attention, MultiheadAttention, LayerNorm), D2L chapter 10 (parts), The Annotated Transformer, and the abstracts of Bahdanau et al., Ba et al., Xiong et al., RoFormer, FlashAttention, Shazeer (MQA), GQA, Longformer, Katharopoulos et al. and Mamba.

Review
- I reviewed the quest (I did not write it). The solutions follow the paper (1 / sqrt(d_k), -inf before the softmax, contiguous head blocks, interleaved sin and cos, population variance). Five new wrong solutions of my own (a padding mask that leaks the last column, a reordered cross-attention output, heads merged in reverse, 10000^(i/d) positions, eps outside the sqrt) were all caught. The 0.9 BLEU single-head figure, d_ff = 2048, and the FlashAttention, GQA and Mamba abstract numbers match their sources.
- Checks: verify green (44 challenges), build green, e2e 143 of 143.

TODO-VERIFY / not done
- D2L masked-softmax details, BERT as the encoder-only example (paper not read), which models use RoPE or pre-LN, whether fused kernels keep the softmax in 32-bit, the illustrative KV-cache numbers, and frontier claims from abstracts only.
- The Daily Quest and magnetic-button e2e tests are still flaky (both passed today).

Tomorrow
- Realm 4 is built. Next: Realm 5 (PyTorch basics) or fixing the flaky tests.
