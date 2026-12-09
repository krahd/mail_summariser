# mail_summariser - Project Status

Last updated: 2026-12-09 16:55

## Purpose

mail_summariser is a local-first email situational-awareness system with:

- a FastAPI backend
- a browser client as the active product surface
- a macOS SwiftUI client source tree whose deployment is currently paused

It supports a resettable sample mailbox for onboarding and testing, live IMAP/SMTP workflows, provider-backed summaries, and deterministic fallback summaries when providers are unavailable or return invalid output.

## Current state

### Synthetic mail request contract (prototype)

- `scripts/bridge_mail_fixture.py` provides a standalone, standard-library-only JSON request experiment over immutable fictional messages. It supports health, metadata-only search and unread listing, and explicit synthetic thread retrieval. Requests are size-capped and schema-checked; unsupported operations and live-source selectors fail closed. It does not import the backend, access accounts or applications, perform network calls, read real mail or implement a trusted bridge operation.
- `tests/test_bridge_mail_fixture.py` passed 11 isolated standard-library tests in the development environment. The committed source and test blobs were checked against the tested bytes. Full project regression and native bridge/Outlook acceptance have not been run. No production runtime, account, permission or deployment changed. Any real-source integration requires a separately reviewed, authorised data-access and disclosure boundary; this prototype does not provide one. See `docs/SYNTHETIC_MAIL_REQUEST_CONTRACT.md`.

### Isolated onboarding first version (draft, 6 October 2026)

- The current browser client now has an explicit synthetic-only launch path: `python scripts/run_demo.py`, on loopback port 8767 by default. `backend/demo.py` supplies a process-level isolation boundary, an ephemeral database, eight fictional indexed messages and default-deny route access. It does not read the normal mail database or allow live mailbox/model/SMTP operations.
- Onboarding explains triage evidence, local excerpt digests, simulation, per-message previews and undo. The existing UI is reused; settings and send controls are hidden in the locked demo. Normal backend/client mode is preserved.
- Demo previews expire after five minutes, are bound to the current plan and safety state, and are single-use. Apply/archive/undo refresh the synthetic index; repeated sync does not duplicate or resurrect moved entries. Failed sample undo preserves recovery. Cancellation and newer requests invalidate pending browser results and confirmations.
- `docs/ISOLATED_DEMO.md` records the safety contract, run path, manual acceptance and remaining gates. `scripts/validate_demo_api.py` passed 19 in-process acceptance tests with network/provider/SMTP calls trapped. Focused existing action/index/triage/router checks passed. Full regression passed with 205 passed and 1 expected skip, including the final index-recovery additions. The initial independent review found three issues: hidden-control browser tests, post-undo index-failure recovery, and swallowed dashboard failures. Repairs add visible-control acceptance, explicit completed-operation/index-warning outcomes, a nondestructive rebuild control, stale-index read rejection and truthful caller status. Five mocked client-state regressions also pass. Repair CI exercised all new recovery/cancellation/error flows successfully, then exposed a narrow-screen overflow. Header status text now wraps and the strict mobile overflow assertion passes. The next real mobile interaction exposed the fixed footer covering Cancel; narrow-screen footers now remain in document flow. Mobile onboarding and action-preview screenshots are retained. Runtime head f67dbe5c passed ordinary CI37509282224 and synthetic ChromiumCI37509282239: 19 guarded API tests and 15 browser scenario groups, with zero external browser requests. Four actual desktop/mobile screenshots were inspected. See docs/ISOLATED_DEMO_ACCEPTANCE.md for immutable source/evidence identities. Independent recheck closed the initial three findings, then reproduced a reset/detail response race. Reset now clears selected identities and invalidates both detail generations immediately after confirmation, with explicit pending/failure text. Nine mocked client-state regressions pass; real held success/error responses in both views and failed-reset recovery were added to Chromium acceptance. Mobile rows reserve subject width while retaining dates in selected-message detail; screenshot capture waits for the active panel to settle and disables capture animations. Exact-head CI and final independent recheck for these bounded changes are pending. No browser pass is claimed from source inspection.
- The scoped CI workflow exercises real synthetic Chromium interactions and retains small screenshots/check summaries. Native deployment, live-account/privacy/security/provider-compatibility acceptance, paid release and demand validation remain gated. No mailbox credentials/content, outbound mail, OAuth, model transmission, deployment or release were used for this implementation.


The repository currently contains two active runtime surfaces, one paused client source tree, and one documentation surface:

- `backend/` for API, storage, mail integration, summary orchestration, and model-runtime control
- `webapp/` for the active browser UI
- `macos-app/` for the desktop client source; deployment, notarisation, and end-user distribution are paused
- `docs/` for the GitHub Pages project website served from `main:/docs`

Key implemented backend areas:

- app entrypoint and router mounting in `backend/app.py`
- route decomposition across:
  - `backend/routers_runtime_models.py`
  - `backend/routers_settings.py`
  - `backend/routers_actions.py`
  - `backend/routers_summaries.py`
  - `backend/routers_saved_scopes.py`
  - `backend/routers_triage.py`
  - `backend/routers_devtools.py`
- shared app-module resolution in `backend/router_context.py`
- SQLite persistence in `backend/db.py`
- SQLite-backed local mail index tables, sync state, and query helpers in `backend/db.py`, `backend/mail_index_service.py`, and `backend/routers_mail_index.py`
- persisted saved-scope storage, default scope seeding, and scope-backed summary helpers in `backend/db.py`, `backend/saved_scope_service.py`, and `backend/routers_saved_scopes.py`
- provider abstraction in `backend/llm_provider_clients.py`
- summary orchestration and fallback handling in `backend/summary_service.py`
- runtime/provider operations in `backend/model_provider_service.py`
- backwards-compatible multi-account settings storage, read masking, and legacy-derived default account rendering in `backend/app.py`, `backend/routers_settings.py`, and `backend/schemas.py`
- live IMAP/SMTP mailbox handling in `backend/mail_service.py`, including explicit authentication and mailbox-selection failure reporting plus per-message action failure tracking
- mailbox discovery in `backend/mail_service.py` and `backend/routers_mailboxes.py`, including deterministic sample folders, legacy single-account fallback, and per-account aggregate listing
- server-side IMAP search in `backend/mail_service.py` and mailbox-scoped summary routing in `backend/routers_summaries.py`, including selected-account / selected-mailbox filtering, bounded fetches, and composite live message IDs
- read-only triage dashboard computation in `backend/triage_service.py` and `backend/routers_triage.py`, including heuristic bucket counts and summary jobs projected from the local index

## Active focus

Current focus is stability, safety, and product clarity of the local-first workflow:

- preserving secret masking semantics
- keeping fake-mail dev tooling strictly gated
- hardening the backend plus browser client as the active personal-use workflow
- keeping the paused macOS client source from drifting against backend contracts without treating it as a deployment target
- continuing malformed-input hardening and endpoint-level fuzz coverage
- keeping live IMAP/SMTP failures explicit so authentication, mailbox selection, and per-message action errors are surfaced instead of being swallowed
- keeping end-user surfaces focused on the sample mailbox and live mailbox concepts rather than internal dummy-mode naming
- keeping the browser first-run path grounded in real sample messages and explicit empty-result handling
- keeping mailbox discovery, legacy-account compatibility, composite-ID action handling, and saved-scope query semantics aligned
- keeping the saved-scope evaluator narrow, predictable, and backed by the local index only
- keeping the triage dashboard read-only, transparent, and anchored in the local index
- keeping the new local mail index additive while `/summaries` still uses IMAP search for now
- keeping live summary search scoped to selected accounts and mailboxes
- keeping mailbox mutations behind the preview/apply contract and honouring safe mode / dry-run so live actions cannot mutate during testing

## Architecture

The backend is the system of record for settings, mailbox integration, summaries, actions, logs, and runtime/model controls. The browser client is the active UI. The macOS client source also calls backend HTTP APIs, but deployment is paused.

### Architecture diagram

<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="470" viewBox="0 0 1040 470" role="img" aria-labelledby="mail-arch-title mail-arch-desc">
  <title id="mail-arch-title">mail_summariser architecture</title>
  <desc id="mail-arch-desc">The active browser client and paused macOS source call FastAPI routes backed by mail services, a local mail index, SQLite persistence, summary providers, and runtime model control.</desc>
  <defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0 0 L10 5 L0 10 z" /></marker></defs>
  <rect x="40" y="80" width="180" height="70" rx="10" fill="none" stroke="black" /><text x="130" y="110" text-anchor="middle" font-size="14">webapp/</text><text x="130" y="130" text-anchor="middle" font-size="12">browser client</text>
  <rect x="40" y="230" width="180" height="70" rx="10" fill="none" stroke="black" /><text x="130" y="260" text-anchor="middle" font-size="14">macos-app/</text><text x="130" y="280" text-anchor="middle" font-size="12">paused SwiftUI source</text>
  <rect x="300" y="145" width="210" height="90" rx="10" fill="none" stroke="black" /><text x="405" y="180" text-anchor="middle" font-size="14">backend/app.py</text><text x="405" y="202" text-anchor="middle" font-size="12">FastAPI app and</text><text x="405" y="220" text-anchor="middle" font-size="12">router mounting</text>
  <rect x="590" y="40" width="190" height="70" rx="10" fill="none" stroke="black" /><text x="685" y="70" text-anchor="middle" font-size="14">mail services</text><text x="685" y="90" text-anchor="middle" font-size="12">sample, IMAP, SMTP</text>
  <rect x="590" y="145" width="190" height="70" rx="10" fill="none" stroke="black" /><text x="685" y="174" text-anchor="middle" font-size="14">summary service</text><text x="685" y="194" text-anchor="middle" font-size="12">provider fallback</text>
  <rect x="590" y="250" width="190" height="70" rx="10" fill="none" stroke="black" /><text x="685" y="280" text-anchor="middle" font-size="14">SQLite database</text><text x="685" y="300" text-anchor="middle" font-size="12">settings, jobs, logs, mail index, saved scopes</text>
  <rect x="820" y="145" width="180" height="80" rx="10" fill="none" stroke="black" /><text x="910" y="176" text-anchor="middle" font-size="14">model providers</text><text x="910" y="198" text-anchor="middle" font-size="12">Ollama, OpenAI,</text><text x="910" y="216" text-anchor="middle" font-size="12">Anthropic, fallback</text>
  <rect x="590" y="360" width="190" height="70" rx="10" fill="none" stroke="black" /><text x="685" y="390" text-anchor="middle" font-size="14">tests/scripts</text><text x="685" y="410" text-anchor="middle" font-size="12">validation and hygiene</text>
  <line x1="220" y1="115" x2="300" y2="175" stroke="black" marker-end="url(#arrow)" /><line x1="220" y1="265" x2="300" y2="205" stroke="black" marker-end="url(#arrow)" /><line x1="510" y1="170" x2="590" y2="75" stroke="black" marker-end="url(#arrow)" /><line x1="510" y1="190" x2="590" y2="180" stroke="black" marker-end="url(#arrow)" /><line x1="510" y1="215" x2="590" y2="285" stroke="black" marker-end="url(#arrow)" /><line x1="780" y1="180" x2="820" y2="185" stroke="black" marker-end="url(#arrow)" /><line x1="685" y1="320" x2="685" y2="360" stroke="black" marker-end="url(#arrow)" />
</svg>

## UI and UX audit

Current browser UI state:

- The browser client is a static HTML/CSS/JavaScript app with Main, Triage, Log, Settings, and Help surfaces.
- The Main surface uses a three-column desktop layout: quick filters and advanced query, digest and message review, and scoped job actions.
- The Log surface is a timeline-style view with text, status, and undoable filters.
- Settings are split into a basic screen and an advanced screen; advanced controls include provider prompts, provider keys, Ollama lifecycle, model tools, backend targeting, fake-mail tools, database reset, and backend shutdown.
- The previous temporary approval-stage mockups have been removed because the key web UI decisions were either implemented in production or superseded.

Implemented UI/UX changes:

- The first screen is now task-first. The previous overview band was removed, so the first viewport moves directly from header and tabs into quick filters, digest status, message review, and job actions.
- User-facing copy now presents the internal `dummyMode` capability as "Sample Mailbox" in the browser and macOS settings UI.
- The sample-mailbox switch moved out of the global top navigation and into Settings. The health strip shows `Mailbox: Sample` or `Mailbox: Live`.
- Quick filters were renamed to practical task labels: `Unread Mail`, `Needs Reply`, `Finance`, and `All Messages`.
- The default `Unread Mail` quick filter no longer injects a `today` keyword, so the resettable sample mailbox returns messages on first run.
- Empty searches now create an explicit no-message job with the summary text "No messages matched this search..." and log `summary_provider` as `status=empty`, `provider=none`, `model=none`.
- The browser disables job actions for empty jobs and shows a clearer no-message detail state.
- Disabled browser action buttons now use a muted inactive treatment rather than a faded active-colour treatment.
- Message dates are formatted for scanning, with stable table widths for date and sender columns.
- The rendered message table now uses fixed columns, wrapping, and a wider review split to prevent horizontal table scroll in the desktop review pane.
- Browser settings loading now preserves a manually selected backend URL instead of overwriting it with the backend's stored `backendBaseURL`.
- Developer fake-mail tooling remains gated by `MAIL_SUMMARISER_ENABLE_DEV_TOOLS` and is still separate from the end-user sample mailbox.
- The browser now includes a read-only Triage surface that groups local-index mail into heuristic buckets, shows counts and sample messages, and supports bucket summaries plus message drill-down.

Rendered validation:

- `scripts/validate_rendered_ui.py` starts isolated backend and static-web instances, then drives Chromium through first load, triage empty/dashboard states, sample digest generation, empty-result handling, the settings/live-mode toggle, and a mobile settings viewport.
- The rendered validator checks page identity, console warnings/errors, page overflow, message-table overflow, Sample Mailbox copy, triage bucket cards, message drill-down, enabled/disabled action states, and screenshot capture.
- CI installs Chromium and required browser dependencies, then runs the rendered UI regression on the Ubuntu Python 3.11 test job.

Remaining UI ideas:

- Continue refining dense desktop and mobile layouts as real usage patterns emerge.

## Sample mailbox assessment

The internal `dummyMode` setting is still required for tests, onboarding, documentation examples, and safe local verification. It stays in the backend and test suite for API compatibility and validation.

Product recommendation:

- Implemented: end-user clients present the capability as "Sample Mailbox".
- Implemented: the browser mode switch now lives in Settings rather than the global top navigation.
- Implemented: fake-mail dev tools remain developer-only integration tooling and are not merged conceptually with the end-user sample mailbox.
- Implemented: the default sample-mail quick filter returns built-in sample messages.
- Implemented: sample jobs, logs, and undo entries continue to use in-memory stores and reset when switching to live mode or resetting the database.

Current implementation notes:

- `dummyMode` is persisted as a setting.
- Dummy jobs, logs, and undo entries use the in-memory `backend/dummy_state.py` store rather than the SQLite job/log tables.
- Switching from dummy mode to live mode resets dummy session state, which prevents old dummy jobs from being acted on after the mode change.
- Database reset restores default settings, restores default saved scopes, and resets dummy state.
- Sample mailbox mode exercises the same summary/action endpoints as live mode, which is valuable for tests.

## Main request flow

<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="350" viewBox="0 0 1040 350" role="img" aria-labelledby="mail-flow-title mail-flow-desc">
  <title id="mail-flow-title">mail_summariser summary flow</title>
  <desc id="mail-flow-desc">A client requests a summary, backend loads mail and settings, summary service calls provider or fallback, and returns persisted results.</desc>
  <defs><marker id="flowarrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0 0 L10 5 L0 10 z" /></marker></defs>
  <rect x="30" y="140" width="135" height="65" rx="10" fill="none" stroke="black" /><text x="97" y="168" text-anchor="middle" font-size="12">Client requests</text><text x="97" y="186" text-anchor="middle" font-size="12">summary</text>
  <rect x="210" y="140" width="135" height="65" rx="10" fill="none" stroke="black" /><text x="277" y="168" text-anchor="middle" font-size="12">Load mail</text><text x="277" y="186" text-anchor="middle" font-size="12">and settings</text>
  <rect x="390" y="140" width="135" height="65" rx="10" fill="none" stroke="black" /><text x="457" y="168" text-anchor="middle" font-size="12">Build summary</text><text x="457" y="186" text-anchor="middle" font-size="12">request</text>
  <rect x="570" y="140" width="135" height="65" rx="10" fill="none" stroke="black" /><text x="637" y="168" text-anchor="middle" font-size="12">Call provider</text><text x="637" y="186" text-anchor="middle" font-size="12">or fallback</text>
  <rect x="750" y="140" width="135" height="65" rx="10" fill="none" stroke="black" /><text x="817" y="168" text-anchor="middle" font-size="12">Persist result</text><text x="817" y="186" text-anchor="middle" font-size="12">in SQLite</text>
  <rect x="930" y="140" width="90" height="65" rx="10" fill="none" stroke="black" /><text x="975" y="168" text-anchor="middle" font-size="12">Return</text><text x="975" y="186" text-anchor="middle" font-size="12">JSON</text>
  <line x1="165" y1="172" x2="210" y2="172" stroke="black" marker-end="url(#flowarrow)" /><line x1="345" y1="172" x2="390" y2="172" stroke="black" marker-end="url(#flowarrow)" /><line x1="525" y1="172" x2="570" y2="172" stroke="black" marker-end="url(#flowarrow)" /><line x1="705" y1="172" x2="750" y2="172" stroke="black" marker-end="url(#flowarrow)" /><line x1="885" y1="172" x2="930" y2="172" stroke="black" marker-end="url(#flowarrow)" />
</svg>

## Setup and run

Backend:

```bash
./start_backend.sh
```

Web app:

```bash
python -m http.server 8000 --directory webapp
```

Contributor install:

```bash
python3 -m pip install -e . -r dev-requirements.txt
```

Validation commands:

```bash
pytest -q
./scripts/validate_full_stack.sh
python scripts/validate_full_stack.py
python -m playwright install chromium
python scripts/validate_rendered_ui.py
./scripts/check_repo_hygiene.sh
```

## Configuration

- Settings persist in SQLite (`backend/data/mail_summariser.sqlite3` by default).
- The persisted API setting remains named `dummyMode`, but user-facing clients present it as "Sample Mailbox".
- `safeMode` defaults to on; disabling it is required before live bulk actions mutate mail.
- `archiveMailbox` is available globally and per mail account; per-account values override the global target for archive actions.
- Secrets returned from settings routes are masked.
- Writing masked sentinel values (for example `__MASKED__`) does not overwrite persisted secrets.
- Provider error messages are redacted before fallback text or metadata is returned.
- Dev fake-mail routes are gated by `MAIL_SUMMARISER_ENABLE_DEV_TOOLS`.
- `pyproject.toml` and `backend/requirements.txt` are aligned on runtime dependencies, including `modelito==1.4.3`, FastAPI, Pydantic, Uvicorn, OpenAI, and Anthropic.
- Local `.env` files are ignored. The previously tracked `.env` file has been removed from the working tree, and the hygiene guard flags exact tracked `.env` files and tracked backend SQLite databases.
- The local `ignore/` scratch directory is ignored so prompt-pack notes and other ad hoc material stay out of git.

## Important files

- `README.md`: project overview
- `backend/app.py`: FastAPI entrypoint and router mounting
- `backend/router_context.py`: runtime/test app-module parity
- `backend/db.py`: persistence
- `backend/mail_index_service.py`: local mail index sync orchestration
- `backend/routers_mail_index.py`: local mail index API routes
- `backend/saved_scope_service.py`: saved-scope storage, defaults, and index-backed scope evaluation
- `backend/routers_saved_scopes.py`: saved-scope CRUD, message listing, and scope summaries
- `backend/routers_triage.py`: triage dashboard and bucket summary routes
- `backend/summary_service.py`: summary orchestration and fallback handling
- `backend/model_provider_service.py`: provider runtime controls
- `backend/llm_provider_clients.py`: provider abstraction
- `webapp/api.js`: browser API contract surface
- `backend/triage_service.py`: local-index triage heuristics and dashboard projection
- `tests/test_saved_scopes.py`: saved-scope defaults, CRUD, evaluation, and summary coverage
- `tests/test_triage_dashboard.py`: triage dashboard endpoint and bucket summary coverage
- `docs/index.html`, `docs/site.css`, `docs/site.js`: GitHub Pages website source
- `docs/assets/`: website diagrams and product screenshot
- `tests/`: backend/API and robustness test suite
- `scripts/validate_full_stack.py` and `scripts/validate_full_stack.sh`: startup validation
- `scripts/validate_rendered_ui.py`: Playwright rendered UI regression
- `scripts/check_repo_hygiene.sh`: repository hygiene guard

## Recent audit status

**Phase 10 — Personal-use safety audit and macOS deployment pause (2026-06-17):**
- Paused macOS app deployment as a product decision. The active user path is now backend plus browser client; `macos-app/` remains in source control, but notarisation, release distribution, and end-user positioning for the macOS app are deferred.
- Reframed the project as a local-first email situational-awareness system in `README.md` and this status snapshot.
- Made safe mode the default (`backend/config.py`, `backend/schemas.py`, `backend/fake_mail_server.py`). Real mailbox actions now require explicitly disabling safe mode or they record `dry_run` logs and mutate nothing.
- Tightened the preview/apply action path (`backend/routers_actions.py`): apply now operates only on preview-selected changed items, derives indexed unread/flagged/replied state from flags, records undo only for actual changes, and synchronises the local SQLite mail index after mark-read, tag, archive, and their undo paths.
- Tightened live IMAP flag actions (`backend/mail_service.py`): mark-read, restore-unread, add-tag, and remove-tag fetch current flags first and return only messages that actually changed; failed flag fetches are reported as per-message failures rather than silent skips.
- Tightened archive (`backend/mail_service.py`): live archive requires IMAP `MOVE` plus `UIDPLUS`, no longer falls back to COPY + `\Deleted` + EXPUNGE, supports per-account archive mailbox targets, and fails unsupported accounts without creating an unsafe undo payload.
- Multi-account summary search now uses enabled `mailAccounts` by default when no explicit `accountIds` filter is supplied.
- Browser settings now expose per-account archive mailbox targets and no longer make remote Google Fonts requests.
- The paused macOS search view now calls the current job-scoped action apply route instead of removed legacy action endpoints.
- Validation completed: focused action/client tests passed with 36 passed, full `backend/.venv/bin/python -m pytest -q` passed with 199 passed and 1 skipped, `node --check webapp/app.js`, `node --check webapp/api.js`, `./scripts/check_repo_hygiene.sh`, `git diff --check`, and `backend/.venv/bin/python scripts/validate_full_stack.py` passed. Rendered UI validation was attempted; after local port binding was allowed it failed because Playwright is not installed in `backend/.venv`.

**Phase 09 — Browser multi-account setup, index/sync controls, and triage-first workflow (2026-06-17):**
- Added a Mail Accounts editor to the browser Settings screen (`webapp/index.html`, `webapp/app.js`, `webapp/styles.css`): add/edit/remove/disable entries in `mailAccounts`, per-account password masking (`__MASKED__` is preserved when left blank), per-account "Discover Mailboxes" (via `GET /mail/accounts/{id}/mailboxes`), folder selection for indexing, and "Sync Now" (via `POST /mail/index/sync`) with a per-account last-sync status line. Sync indexes INBOX only until folders are selected; after a sync the triage dashboard refreshes.
- Added `indexMailboxes: list[str]` to `MailAccountSettings` (`backend/schemas.py`); it round-trips through `POST/GET /settings` and is covered by `tests/test_multi_account_settings.py::test_index_mailboxes_round_trip`.
- Made Triage the primary landing surface (M1.7): Triage is the first, default-active tab; the studio tab is renamed "Review & Act"; generating a triage bucket summary continues to load the job into the action panel and switch to Review & Act, with a status hint pointing at the bulk-action preview.
- Extended `tests/test_web_contract.py` to assert the account editor, archive scoped action, confirm panel, action toast, safe-mode/archive settings inputs, and the triage-first default tab.
- Validation completed: `pytest -q` (194 passed, 1 skipped), `./scripts/check_repo_hygiene.sh`, `node --check` on the webapp JS. Rendered UI validation still not run locally (no `playwright` in `backend/.venv`; CI runs it). The rendered validator already drives triage via an explicit tab click and the bucket-summary flow opens Review & Act before submitting a search, so the triage-first default is compatible.

**Phase 08b — Archive/move-to-folder bulk action with move-back undo (2026-06-17):**
- Added `move_messages` and `move_messages_back` in `backend/mail_service.py`. Moves group by source account/mailbox and live IMAP archive now requires IMAP MOVE (RFC 6851) plus UIDPLUS so undo can target the moved message. The previous COPY + `\Deleted` + EXPUNGE fallback has been removed. Sample mailbox and the fake-mail environment move by reassigning a per-message `mailbox` field.
- Wired `archive` into the preview/apply contract (`backend/routers_actions.py`): `archive` is a third action kind, the preview reports the source mailbox and `targetMailbox` (the `archiveMailbox` setting, default `Archive`), apply records a `move` undo payload carrying source/target mailbox and post-move uid, and the undo dispatch moves messages back.
- Extended the fake-mail environment with a per-message `mailbox` (default `INBOX`) and a `mailbox_for` helper for assertions.
- Browser: added an "Archive (move to folder)" scoped action plus the confirmation line showing the destination folder.
- Promoted undo to a first-class surface (M1.5): applying actions now shows a dismissible action toast with an Undo control that reverses the just-applied actions by log id, alongside the existing Log-tab per-action undo and the global Undo Last button (`webapp/index.html`, `webapp/app.js`, `webapp/styles.css`).
- Added coverage: live archive move + undo round trip through the fake mail environment (`tests/test_backend_mail_flow.py`), sample-mailbox archive undoability (`tests/test_action_preview_apply.py`), and `_imap_move_messages`/`_parse_copyuid` unit tests for MOVE, missing MOVE/UIDPLUS capability, failed MOVE, and missing COPYUID response paths (`tests/test_multi_account_actions.py`).
- Validation completed: `pytest -q` (193 passed, 1 skipped), `./scripts/check_repo_hygiene.sh`, `node --check` on the webapp JS. Rendered UI validation still not run locally (no `playwright` in `backend/.venv`; CI runs it).

**Phase 08 — Multi-account actions, preview/apply, and dry-run safe mode (2026-06-17):**
- Made composite ids (`account|mailbox|uid`) the canonical action identifier. Added `_split_composite_id`, `_plan_action_groups`, `_resolve_action_account`, and a shared `_apply_grouped_message_action` core in `backend/mail_service.py` so `mark_messages_read`, `restore_messages_unread`, `add_keyword_tag`, and `remove_keyword_tag` route per account/mailbox, open one connection per group against the selected mailbox, and aggregate changed/failed ids. Non-composite ids still route to the legacy single account against INBOX so the sample mailbox and existing tests keep working. Removed the now-redundant `_imap_add_flag`/`_imap_remove_flag` helpers.
- Added `unroutable_message_ids` to flag messages whose account is missing or disabled.
- Replaced the direct `/actions/mark-read` and `/actions/tag-summarised` routes with a job-scoped `POST /actions/jobs/{job_id}/preview` and `POST /actions/jobs/{job_id}/apply` contract in `backend/routers_actions.py`. Preview is a non-mutating, advisory plan (per-message current→planned state, per-account/mailbox groups, skip reasons, warnings). Apply now sends only preview-selected changed ids to the action functions, so already-read/already-tagged/skipped messages are not mutated or pushed into undo. `/actions/email-summary`, undo routes, and `/logs` are unchanged.
- Added the `safeMode` and `archiveMailbox` settings (`backend/config.py`, `backend/schemas.py`). `safeMode` now defaults to on. When `safeMode` is on, or a request sets `dryRun`, apply records a `dry_run` log, pushes no undo, and returns the preview without mutating the mailbox.
- Added `ActionPreview`, `ActionPreviewItem`, `ActionPreviewGroup`, and `ActionApplyResult` schemas.
- Browser UI moved to preview → confirm → apply: `webapp/api.js` exposes `previewAction`/`applyAction`; `webapp/app.js` shows a confirmation panel (counts, warnings, safe-mode notice) before applying; `webapp/index.html` adds the confirm panel plus Safe-mode and Archive-mailbox settings inputs; the mailbox health chip shows a Safe-mode indicator.
- Added regression coverage: `tests/test_multi_account_actions.py` (composite-id helpers, per-account/mailbox routing, disabled/unresolved accounts) and `tests/test_action_preview_apply.py` (preview counts, invalid action rejection, apply undoability, safe-mode and dry-run no-mutation). Migrated `tests/test_backend_mail_flow.py`, `tests/test_router_decomposition.py`, `tests/test_router_error_paths.py`, and `tests/test_fuzz_settings_actions_payloads.py` to the preview/apply routes.
- Validation completed: `pytest -q` (187 passed, 1 skipped), `./scripts/check_repo_hygiene.sh`. Rendered UI validation (`scripts/validate_rendered_ui.py`) not run locally: the `playwright` Python package is absent from `backend/.venv`; CI still runs it. JS syntax checked with `node --check`.

**Phase 07 — Triage dashboard for email control (2026-06-08):**
- Added a read-only triage dashboard route at `GET /mail/triage/dashboard` plus a bucket summary route at `POST /mail/triage/buckets/{bucket_id}/summary`.
- Added `backend/triage_service.py` to derive transparent heuristic buckets from the local index: reply-needed candidates, flagged, deadlines, mailing lists, stale unread, bulk archive candidates, and recent unread.
- Added a Triage surface in the browser UI with scope controls, totals, bucket cards, sample drill-down, and a bucket summary button that reuses the existing summary canvas.
- Added backend and rendered regression coverage for dashboard totals, bucket heuristics, clamped limits, empty-state handling, bucket summaries, drill-down, and no horizontal overflow.
- Validation completed: `pytest -q`, `python3.11 scripts/validate_rendered_ui.py`, `./scripts/check_repo_hygiene.sh`, and `git diff --check` all passed.

**Phase 06 — Saved scopes that recreate useful MailMate smart mailboxes (2026-06-08):**
- Added a persisted `saved_scopes` table with default MailMate-like scope definitions, including unread-or-flagged inbox mail, flagged mail, unread mail, Fing list mail, and a finance scope for the existing quick-filter semantics.
- Added `backend/saved_scope_service.py` for default seeding, CRUD, saved-scope ID generation, and a narrow evaluator over local mail index fields: accounts, mailboxes, excludeMailboxes, unread, flagged, keyword/tag/listId/sender/subject matching, and `any`/`all` grouping.
- Added `backend/routers_saved_scopes.py` with `GET/POST/PUT/DELETE /mail/scopes`, `GET /mail/scopes/{scope_id}/messages`, and `POST /mail/scopes/{scope_id}/summary`.
- Scope summaries now use the local index only, project cached body preview/body text into normal summary jobs, and persist `scopeId` in the job criteria without triggering automatic IMAP sync.
- App startup and database reset now restore the default scopes so the MailMate-style sidebar model is always available after a fresh launch or reset.
- Added regression coverage for default scope creation, reset restoration, custom scope CRUD, unread-or-flagged matching, Deleted/Junk exclusion, `List_Fing` matching, empty-result summary handling, and scope summary job creation.
- Validation completed: `pytest -q tests/test_saved_scopes.py tests/test_db_init.py tests/test_database_reset.py tests/test_router_decomposition.py tests/test_web_contract.py`, `pytest -q tests/test_backend_mail_flow.py`, `pytest -q`, `./scripts/check_repo_hygiene.sh`, and `git diff --check` all passed.

**Phase 01 — Live IMAP hardening before architecture changes (2026-06-08):**
- Hardened `_imap_connection(...)` so IMAP login is attempted whenever a username is present, login failures raise `MailServiceError`, and `select('INBOX')` non-OK responses fail explicitly instead of being treated as empty mailboxes.
- Hardened SMTP sending so configured credentials trigger `smtp.login(...)`, login failures raise `MailServiceError`, and password values stay redacted in error text.
- Extended per-message action handling so mark-read, restore-unread, add-tag, and remove-tag paths report `failed_message_ids` while keeping best-effort success for the messages that did update.
- Updated action routes to return the new optional failure metadata without breaking existing `status: ok` responses or undo behaviour.
- Added regression coverage for bad IMAP login, mailbox selection failure, SMTP login failure, password redaction, failed message IDs, and the summary route returning HTTP 400 on IMAP auth errors.
- Validation completed: `pytest -q tests/test_imap_hardening.py`, `pytest -q tests/test_backend_mail_flow.py`, `pytest -q tests/test_fuzz_summary_payloads.py`, `pytest -q tests/test_fuzz_settings_actions_payloads.py`, `pytest -q`, `./scripts/check_repo_hygiene.sh`, and `git diff --check` all passed.

**Phase 04 — Server-side IMAP search and mailbox-scoped summaries (2026-06-08):**
- Extended `SearchCriteria` with `accountIds`, `mailboxes`, `flagged`, `since`, `before`, `listId`, and a clamped `limit` while preserving the existing keyword / sender / recipient / tag / read-state fields.
- Added IMAP search-term building for `UNSEEN`, `SEEN`, `FLAGGED`, `UNFLAGGED`, `FROM`, `TO`, `TEXT`, `KEYWORD`, `SINCE`, `BEFORE`, and `HEADER List-Id`, and refactored live search so it selects the requested mailbox before searching.
- Live summaries now search the selected account and mailbox set, fetch only the bounded result set, and persist composite live message IDs of the form `account_id|mailbox_path|uid` together with account and mailbox metadata for later action parsing.
- Dummy/sample mailbox behaviour continues to work and ignores the new scoping fields for now, keeping onboarding and offline tests stable.
- Added regression coverage for new schema fields, limit clamping, mailbox selection, `UNSEEN`/`FLAGGED`/`KEYWORD` search terms, composite IDs, mailbox-selection failures, and dummy-mode compatibility.
- Validation completed: `pytest -q tests/test_imap_hardening.py`, `pytest -q tests/test_fuzz_summary_payloads.py`, `pytest -q tests/test_web_contract.py`, `pytest -q tests/test_backend_mail_flow.py`, `pytest -q`, `./scripts/check_repo_hygiene.sh`, and `git diff --check` all passed.
- Known limitation: action routes still treat composite IDs as opaque until phase 08, so live mailbox-scoped summary actions are intentionally not expanded in this phase.

**Phase 05 — Local incremental mail index (2026-06-08):**
- Added idempotent SQLite tables for `mail_accounts_index`, `mailboxes_index`, `messages_index`, and `sync_state`, and made database reset clear them alongside the existing jobs/logs/undo tables.
- Added mail index helpers in `backend/db.py` for account, mailbox, and message upserts plus indexed message queries and sync-state updates.
- Added `backend/mail_index_service.py` and `backend/routers_mail_index.py` with `POST /mail/index/sync`, `GET /mail/index/messages`, and `GET /mail/index/messages/{message_id}`.
- Sync now supports dummy/sample mailbox mode, fake-mail registry mode, and live IMAP mode with bounded UID scans, header/body-preview fetching, flags and keywords capture, `List-Id` extraction, and sync-state updates.
- Added regression coverage for DB schema creation, account/mailbox/message upserts, message re-upserts, dummy/fake/live sync flows, limit clamping, list-ID filtering, unread/flagged filtering, and route registration / browser contract visibility.
- Validation completed: `pytest -q tests/test_mail_index.py tests/test_db_init.py tests/test_database_reset.py tests/test_router_decomposition.py tests/test_web_contract.py`, `pytest -q tests/test_backend_mail_flow.py`, `pytest -q`, `./scripts/check_repo_hygiene.sh`, and `git diff --check` all passed.
- `/summaries` remains on the existing IMAP search path; the new local index is additive and now also backs saved scopes and scope summaries.

**Phase 02 — Multi-account settings model (2026-06-08):**
- Added `MailAccountSettings` schema for individual IMAP/SMTP accounts and exposed `mailAccounts` on `AppSettings`.
- Kept legacy single-account fields intact while deriving a stable `default` account for read responses when no explicit account list is stored.
- Extended secret masking to account-level passwords and preserved stored secrets when masked sentinels are written back.
- Preserved stored `mailAccounts` when legacy clients omit the field, normalised account IDs, and rejected duplicate IDs with HTTP 400.
- Added regression coverage for derived legacy accounts, masked account reads and writes, omission-preserving saves, ID normalisation, duplicate rejection, and legacy coexistence.
- Validation completed: `pytest -q tests/test_multi_account_settings.py`, `pytest -q tests/test_system_message_settings.py`, `pytest -q tests/test_web_contract.py`, `pytest -q tests/test_backend_mail_flow.py`, `pytest -q`, `./scripts/check_repo_hygiene.sh`, and `git diff --check`.
- No summary behaviour changes yet; mailbox discovery and multi-account summary routing remain out of scope for this phase.

**Phase 03 — IMAP mailbox discovery (2026-06-08):**
- Added `MailboxInfo` plus mailbox discovery endpoints at `GET /mail/accounts/{account_id}/mailboxes` and `GET /mail/mailboxes`.
- Hardened LIST parsing to decode quoted names, handle unusual response shapes defensively, treat `\\Noselect` as non-selectable, and raise `MailServiceError` on non-OK LIST responses.
- Exposed deterministic sample mailboxes in dummy mode and kept legacy single-account settings discoverable as `default` when no explicit account list is stored.
- Added regression coverage for escaped LIST names, `\\Noselect`, non-OK LIST failures, legacy account discovery, bad-credentials redaction, and route registration.
- Validation completed: `pytest -q tests/test_mailbox_discovery.py`, `pytest -q tests/test_router_decomposition.py tests/test_web_contract.py`, `pytest -q tests/test_backend_mail_flow.py`, `pytest -q`, `./scripts/check_repo_hygiene.sh`, and `git diff --check`.
- Summary request shape and INBOX-based summary behaviour were left unchanged.

- Route decomposition remains in place across runtime/models, settings, actions, summaries, and dev-tools modules.
- Router parity safeguards exist via router-context and route-decomposition tests.
- Fuzz tests exist for summary, settings/actions, and runtime/model malformed payload contracts.
- Full-stack validation scripts remain available in both shell and Python variants.
- Empty-message summary creation now skips provider calls and records explicit empty-provider metadata.
- Summary length is clamped before provider calls and persistence so malformed or extremely large payload values cannot overflow SQLite.
- Browser and macOS user-facing copy now uses "Sample Mailbox" while preserving the `dummyMode` API field.
- The GitHub Pages website source has been restored in `docs/` with current Sample Mailbox positioning, download links, architecture diagrams, and a rendered product screenshot.
- The Python full-stack validator now selects a free static-web port by default, binds the static server to `127.0.0.1`, watches startup subprocess exits, and includes service log tails in readiness failures. This addresses the macOS CI startup-validation timeout observed against fixed port `8000`.
- The Playwright rendered UI validator is available locally and wired into CI for first-run, empty-result, settings/live-mode, and mobile checks.
- CI run `25518723986` passed after adding the rendered UI regression, Playwright dependency, and expanded fuzz coverage.
- Runtime/model routes now read merged persisted settings for Ollama host and model name.
- Runtime/model fuzz coverage now includes install/stop runtime routes, model serve/download payloads, download-status query strings, and local-model delete query strings.
- Dev fake-mail route fuzz coverage now includes `/dev/fake-mail/status`, `/dev/fake-mail/start`, and `/dev/fake-mail/stop` malformed query/payload shapes with safe disabled-mode mocking.
- Read-endpoint fuzz coverage now includes `/settings`, `/settings/system-message-defaults`, `/health`, and `/jobs/{job_id}/messages/{message_id}` malformed query/path shapes.
- Browser API requests now normalise backend URLs (including missing schemes) and convert low-level fetch network failures into explicit backend-connectivity errors.
- Backend URL settings input now explicitly accepts host:port values and shows examples for both full URLs and host:port format.
- Backend CORS now accepts localhost/127.0.0.1 dev origins on arbitrary ports via `ALLOWED_ORIGIN_REGEX`, preventing runtime/model preflight `OPTIONS` failures on the default webapp port (`8000`).
- Desktop studio layout now uses a narrower actions column to reduce overlap pressure against the central review column on wider main-screen sessions.
- Desktop actions panel spacing is slightly denser (reduced internal padding and action-button gap) to keep controls compact without reducing text readability.
- Main-screen actions checkboxes now align correctly with labels, and the scope-status helper text is italicised for clearer emphasis.
- Advanced settings now groups Ollama controls into Runtime, Local Models, and Discover/Download panels and relies on the existing bottom status bar for runtime/model/catalog feedback.
- Refresh Available Models and Discover Models now disable while running and report explicit success/failure outcomes in the global status line so button activity is visible.
- Local model selection in advanced settings is now a true dropdown populated from available model options.
- Ollama catalog discovery now surfaces backend/provider errors instead of silently reporting a successful zero-model refresh.
- Remote catalog parsing now accepts dict/object payload shapes so Discover Models returns actual names when provider data is available.
- Remote catalog parsing now also accepts plain string payload entries and normalises CLI-style rows that include trailing metadata columns.
- Discover Models now falls back to parsing the Ollama public library page when the CLI remote listing is unavailable, then uses a curated default list only as a final offline fallback.
- Serve/Delete model actions now normalise model identifiers and strip CLI metadata suffixes, avoiding false serve failures when a selected model row includes digest/size/date columns.
- Serving a model now reports a clear "still downloading" state when a pull is in progress, instead of a generic serve failure.
- Discover Models now reports failure when the backend returns an empty catalogue and no longer reports a successful zero-model completion.
- Default provider system messages now give clearer guidance about deadlines, blockers, reply-needed items, grouping related threads, and avoiding invented details.
- Backend prompt construction now explicitly asks for grouped, factual, action-oriented output with short next-step cues when useful.
- Targeted backend tests now lock the updated default system-message copy and `_build_prompt()` guardrails so prompt regressions are caught without relying only on rendered UI coverage.
- Browser advanced settings now includes a prompt checklist beside the editable provider system message.
- The browser UI now includes a bottom status bar that keeps the current status text, mailbox mode, provider, job id, and message count visible.
- Rendered UI validation now asserts the bottom status bar on initial load, after a populated summary, and after an empty-result search so provider, job, status text, and message-count updates stay covered.
- macOS Settings now uses clearer Sample Mailbox wording and includes the same prompt checklist guidance as the browser advanced settings screen.
- The macOS shell now includes a persistent footer strip that mirrors the browser's status visibility with current status text, mailbox mode, provider, runtime health, fake-mail health, job id, and message count.
- The obsolete approval-stage files under `mockups/temporary/` have been removed after their useful web UI decisions were implemented or overtaken by the shipped interface.
- `tag_summarised` actions and undo now honour the saved `summarisedTag` by storing the actual tag in undo payloads.
- Browser backend target initialisation now preserves the browser-selected backend URL during settings loads.
- Dependency declarations and CI install steps now use the project runtime dependency set instead of the stale TestPyPI `modelito==0.1.1` workaround.
- Backend model-provider imports now include compatibility wrappers for older `modelito` Ollama helpers so PyInstaller release binaries still start cleanly when lifecycle/catalog helper exports are missing.
- Repository hygiene now ignores/removes local `.env` state and flags tracked exact `.env` and backend SQLite files.
- Browser rendered validation used Safari screenshot and API checks because Safari WebDriver JavaScript execution is disabled locally.
- Mailbox discovery endpoints now expose per-account and aggregated IMAP mailbox lists, including legacy-account fallback and fake-mail sample folders, and the app/lifetime test harness now resets backend DB path state so top-level `db` imports do not leak across tests.

## Verification status

Historical verification:

- `pytest -q tests/test_mailbox_discovery.py`, `pytest -q tests/test_router_decomposition.py tests/test_web_contract.py`, `pytest -q tests/test_backend_mail_flow.py`, `pytest -q`, `./scripts/check_repo_hygiene.sh`, and `git diff --check`: passed.

Recent verification:

- `backend/.venv/bin/python -m pytest -q tests/test_multi_account_actions.py tests/test_action_preview_apply.py tests/test_backend_mail_flow.py tests/test_web_contract.py`: passed with 36 passed and 1 existing Starlette/httpx deprecation warning.
- `backend/.venv/bin/python -m pytest -q`: passed with 199 passed, 1 skipped, and 1 existing Starlette/httpx deprecation warning.
- `node --check webapp/app.js`: passed.
- `node --check webapp/api.js`: passed.
- `./scripts/check_repo_hygiene.sh`: passed.
- `git diff --check`: passed.
- `backend/.venv/bin/python scripts/validate_full_stack.py`: passed.
- `backend/.venv/bin/python scripts/validate_rendered_ui.py`: attempted; sandboxed run could not bind a loopback port, and the allowed local-binding run failed because Playwright is not installed in `backend/.venv`.
- `pytest -q tests/test_triage_dashboard.py tests/test_router_decomposition.py tests/test_web_contract.py tests/test_saved_scopes.py`: passed with 21 passed.
- `pytest -q`: passed with 174 passed, 1 skipped.
- `python3.11 scripts/validate_rendered_ui.py`: passed.
- `./scripts/check_repo_hygiene.sh`: passed.
- `git diff --check`: passed.
- `pytest -q tests/test_saved_scopes.py tests/test_db_init.py tests/test_database_reset.py tests/test_router_decomposition.py tests/test_web_contract.py`: passed with 17 passed.
- `pytest -q tests/test_backend_mail_flow.py`: passed with 7 passed.
- `pytest -q`: passed with 167 passed, 1 skipped.
- `./scripts/check_repo_hygiene.sh`: passed.
- `git diff --check`: passed.
- `backend/.venv/bin/python -m pytest -q`: passed with 136 passed, 1 skipped, 1 warning.
- `backend/.venv/bin/python -m pytest -q tests/test_validate_full_stack_script.py`: passed with 3 passed.
- `backend/.venv/bin/python -m pytest -q tests/test_web_contract.py tests/test_validate_full_stack_script.py`: passed with 6 passed.
- `backend/.venv/bin/python -m pytest -q tests/test_fuzz_runtime_models_payloads.py`: passed with 11 passed.
- `backend/.venv/bin/python -m pytest -q tests/test_web_contract.py`: passed with 3 passed.
- `backend/.venv/bin/python -m pytest -q tests/test_fuzz_devtools_payloads.py`: passed with 3 passed.
- `backend/.venv/bin/python -m pytest -q tests/test_fuzz_read_endpoints.py`: passed with 4 passed.
- `backend/.venv/bin/python -m pytest -q tests/test_cors_runtime_endpoints.py tests/test_fuzz_read_endpoints.py`: passed with 6 passed.
- `backend/.venv/bin/python -m pytest -q tests/test_cors_runtime_endpoints.py tests/test_runtime_controls.py tests/test_runtime_model_endpoints.py`: passed with 14 passed.
- `backend/.venv/bin/python -m pytest -q tests/test_fuzz_runtime_models_payloads.py tests/test_fuzz_settings_actions_payloads.py tests/test_fuzz_summary_payloads.py tests/test_fuzz_devtools_payloads.py`: passed with 29 passed.
- `backend/.venv/bin/python -m pytest -q tests/test_fuzz_runtime_models_payloads.py tests/test_fuzz_settings_actions_payloads.py tests/test_fuzz_summary_payloads.py tests/test_fuzz_devtools_payloads.py tests/test_fuzz_read_endpoints.py`: passed with 33 passed.
- `backend/.venv/bin/python -m pytest -q tests/test_summary_service_provider_library.py tests/test_fuzz_summary_payloads.py::test_summary_endpoint_skips_provider_when_search_returns_no_messages`: passed with 8 passed.
- `backend/.venv/bin/python -m pytest -q tests/test_fuzz_summary_payloads.py`: passed with 4 passed.
- `backend/.venv/bin/python -m pytest -q tests/test_backend_mail_flow.py tests/test_runtime_model_endpoints.py tests/test_runtime_controls.py tests/test_fuzz_summary_payloads.py tests/test_summary_service_provider_library.py tests/test_web_contract.py`: passed with 32 passed.
- `backend/.venv/bin/python -m pytest -q`: passed with 90 passed, 1 skipped.
- `./scripts/check_repo_hygiene.sh`: passed.
- `git diff --check`: passed.
- `backend/.venv/bin/python -m py_compile scripts/validate_rendered_ui.py scripts/validate_full_stack.py`: passed.
- `backend/.venv/bin/python -m py_compile backend/config.py backend/summary_service.py scripts/validate_rendered_ui.py`: passed.
- `backend/.venv/bin/python -m pytest -q tests/test_system_message_settings.py tests/test_summary_service_provider_library.py tests/test_web_contract.py`: passed.
- `backend/.venv/bin/python -m pytest -q tests/test_runtime_model_endpoints.py tests/test_web_contract.py`: passed with 7 passed.
- `backend/.venv/bin/python -m pytest -q tests/test_runtime_model_endpoints.py tests/test_web_contract.py`: passed with 9 passed.
- `backend/.venv/bin/python -m pytest -q tests/test_runtime_model_endpoints.py tests/test_web_contract.py`: passed with 10 passed.
- `backend/.venv/bin/python -m pytest -q tests/test_runtime_model_endpoints.py tests/test_web_contract.py`: passed with 11 passed.
- `backend/.venv/bin/python -m pytest -q tests/test_runtime_model_endpoints.py tests/test_modelito_basic.py`: passed with 14 passed.
- `python3 scripts/build_backend_binary.py --platform macos --arch arm64`: passed and produced `dist/mail_summariser-backend-macos-arm64`.
- Local packaged binary smoke test on `dist/mail_summariser-backend-macos-arm64 --host 127.0.0.1 --port 8879`: passed with `{"status":"ok"}` from `GET /health`.
- `backend/.venv/bin/python scripts/validate_rendered_ui.py`: passed with local port binding and Chromium launch allowed. Screenshots were written to `/var/folders/z_/872qmw6s5_d1qlyd3xdgsl5r0000gn/T/mail_summariser_rendered_ui/`.
- `backend/.venv/bin/python scripts/validate_rendered_ui.py`: passed after frontend API backend-URL/error-handling changes.
- `backend/.venv/bin/python scripts/validate_rendered_ui.py`: passed after backend URL settings input guidance and format updates.
- `backend/.venv/bin/python scripts/validate_rendered_ui.py`: passed after backend CORS localhost/loopback regex update.
- `backend/.venv/bin/python scripts/validate_rendered_ui.py`: passed after narrowing the desktop actions column in the main studio grid.
- `backend/.venv/bin/python scripts/validate_rendered_ui.py`: passed after tightening actions panel internal spacing.
- `backend/.venv/bin/python scripts/validate_rendered_ui.py`: passed after adding status-message `?` explainers and click-anywhere close behaviour.
- `backend/.venv/bin/python scripts/validate_rendered_ui.py`: passed after adding explicit rendered assertions for explainer modal open/close behaviour.
- `backend/.venv/bin/python scripts/validate_rendered_ui.py`: passed after centralising Ollama status/help into one panel, restoring click-anywhere explainer close behaviour, reducing help-button size, converting local-model input to dropdown, and strengthening refresh/discover button feedback.
- `backend/.venv/bin/python scripts/validate_rendered_ui.py`: passed after improving default prompt guidance, adding the bottom browser status bar, and aligning macOS/browser Sample Mailbox wording.
- `backend/.venv/bin/python scripts/validate_rendered_ui.py`: passed after extending bottom-status assertions beyond initial load and adding the macOS footer status strip.
- `backend/.venv/bin/python scripts/validate_rendered_ui.py`: passed after removing the dedicated Ollama status panel/modal and using bottom-status-only runtime/model/catalog feedback.
- `backend/.venv/bin/python -m pytest -q`: passed with 96 passed, 1 skipped.
- `backend/.venv/bin/python -m pytest -q`: passed with 101 passed, 1 skipped.
- `backend/.venv/bin/python scripts/validate_full_stack.py --attempts 5 --delay 0.5`: passed with local port binding allowed. A first sandboxed run failed because selecting and binding a loopback port was not permitted.
- `./scripts/validate_full_stack.sh`: passed when run with local port binding allowed. A first sandboxed run failed because local binding to `127.0.0.1:8766` was not permitted.
- GitHub CI run `25518723986`: passed, including Ubuntu Python 3.11 rendered UI regression and the cross-platform startup validation matrix.
- Rendered Safari screenshot on `http://127.0.0.1:5173` with backend `http://127.0.0.1:8766`: loaded the updated task-first browser UI.
- Rendered Playwright screenshot on `http://127.0.0.1:8040`: loaded the updated `docs/` project website with `mail_summariser` hero, Sample Mailbox copy, download section, and architecture diagrams.
- API smoke on `POST /summaries` with the default unread sample-mail criteria returned two built-in sample messages.
- API smoke on `POST /summaries` with a no-match keyword returned an explicit empty summary and corresponding `summary_provider` log metadata.

Validation implications:

- Provider-key tests now clear or set controlled environment variables and redaction prevents provider errors from exposing API keys in fallback responses.
- Settings/defaults regression tests now force a temporary SQLite path so they validate startup defaults instead of inheriting a developer's persisted local settings.
- Rendered JavaScript automation now has a Playwright path. Safari WebDriver remains unavailable locally because Safari's "Allow JavaScript from Apple Events" setting is disabled on this machine.

## Risks and limitations

- Homebrew tap publishing credential hardening (31 October 2026): workflow now uses a pinned secondary `actions/checkout` instead of including the publishing token in a Git remote URL. Runtime execution of the changed workflow and provider-side token scope/rotation remain unverified.

- Real IMAP/SMTP workflows involve real credentials and mailbox data; handling must remain conservative.
- Secret masking and masked-write semantics must not regress.
- Dev fake-mail endpoints must remain disabled unless explicitly enabled.
- Behaviour changes across backend/client boundaries require contract discipline.
- Playwright browser installation is now a CI dependency for the Ubuntu Python 3.11 test job; the first CI run passed, but CDN/browser-install availability remains an external dependency.
- Sample mailbox naming is implemented in clients, but backend route and schema names intentionally retain `dummyMode` for compatibility.
- The browser client is the active product surface. macOS source should be kept contract-compatible while deployment is paused, but it is not a release target right now.

## Recurring tasks

- Continue broad malformed-input fuzzing for any remaining lightly covered route shapes.
- Keep browser expectations aligned with backend response contracts; keep paused macOS source from calling removed routes.
- Keep hygiene checks current as packaging and release scripts evolve.
- Add more rendered UI assertions as new workflows land.
- Keep documentation, website, and client copy aligned around "Sample Mailbox" while preserving backend API compatibility.

## Pending tasks

- A per-account mailbox picker now exists for selecting which folders to index in the browser Mail Accounts editor; a mailbox picker for scoping live `/summaries` searches is still unimplemented.
- Live IMAP summaries still use the existing INBOX-based search behaviour. The new local mail index is additive and `/summaries` has not yet been switched over to saved-scope queries.
- Milestone 1 code paths are implemented end to end: multi-account live action routing, the preview/apply contract, dry-run safe mode, mark-read/tag/archive bulk actions, move-back undo, a first-class undo surface, the browser multi-account setup with index/sync controls, and the triage-first workflow.
- Not yet exercised against the owner's real MailMate IMAP accounts. The manual personal acceptance test (configure accounts with safe mode on, sync, summarise, preview, apply, verify in MailMate, undo) remains the outstanding validation before Milestone 1 is considered done in practice.
- macOS app deployment is paused. Milestone 2 should not assume macOS notarisation or app distribution until the browser workflow has passed real-account acceptance testing and the desktop client is deliberately reactivated.

## Next steps

Run the manual personal acceptance test against the real MailMate IMAP accounts with safe mode on first, then off. After Milestone 1 is confirmed useful in daily practice, move to Milestone 2 around a downloadable backend-plus-browser product: positioning, first-run wizard with safe mode on by default, packaging, installer/docs, and a clear local data model. Refine triage bucket heuristics against real inbox patterns as real usage emerges. Outlook/CU Boulder (Microsoft Graph/OAuth) remains deferred to a later connector phase and a candidate premium connector.

## Longer-term steps

1. Keep local-first onboarding reliable through a safe sample mailbox and deterministic fallback behaviour.
2. Strengthen cross-platform validation for backend and clients.
3. Preserve safe handling for live mailbox operations and provider integrations.
4. Expand rendered UI regression checks beyond first-run flows to cover help/explainer overlays, scoped actions, and denser desktop layouts.
5. Keep browser information architecture aligned with backend capabilities; revisit macOS information architecture only if deployment is reactivated.
6. Keep saved-scope defaults and query semantics aligned with sample mailbox and live index data.

## Decisions

- The internal dummy-mode capability remains required for tests and safe local development, but end users see it as "Sample Mailbox".
- Provider failures should degrade gracefully to deterministic fallback summaries.
- Dev-only tooling remains explicit and gated.
- Empty message sets should not be sent to LLM providers.
- Saved scopes are additive, persisted in SQLite, and should not trigger automatic IMAP sync when summarising.
- Saved scopes are persisted in SQLite, restored on startup/reset, and evaluated only against indexed mail data.
- Composite message ids (`account|mailbox|uid`) are the canonical action identifier; live bulk actions route per account/mailbox with no legacy single-account fallback retained as a product compatibility guarantee (the non-composite path now exists only to serve the sample mailbox and tests).
- Mailbox mutations go through an explicit preview then apply contract; safe mode and per-call dry-run force plan-only simulation that records a `dry_run` log and pushes no undo.
- Archive is a folder move, not a flag: live IMAP archive requires MOVE plus UIDPLUS and does not use COPY + `\Deleted` + EXPUNGE fallback. Undo moves messages back to their source mailbox using the post-move uid.
- Triage is the browser's primary landing surface; the digest review and bulk-action panel live in the "Review & Act" tab, which a triage bucket summary opens with the job preloaded.
- macOS app deployment, notarisation, and end-user distribution are paused. The active product surface is the browser client against the local backend; `macos-app/` is retained as source but not positioned as a current download target.
---
Last updated: 2026-12-09 16:55

