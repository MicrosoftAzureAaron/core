# Home Assistant Core candidate-fix beta

## Safety and status

**Do NOT overwrite, replace, upgrade, or mount the production Home Assistant Core
installation or its configuration with this checkout.** This is an isolated
development fork, not a production image or a supported release.

- Fork: <https://github.com/MicrosoftAzureAaron/core>
- Aggregate branch: `beta/core-candidate-fixes-20261223`
- Base: [`21d22a63d3193b03a325297a79d5786f585c84c2`](https://github.com/home-assistant/core/commit/21d22a63d3193b03a325297a79d5786f585c84c2),
  upstream `dev` fetched on December 23, 2026.
- The previous review used `1df285db9e72844c5aad46d6ff8fe47269116c15`.
  This work rechecked the candidates against the newer base above.
- The user's production release is reported as `2026.12.3`; this aggregate is
  based on `2027.1.0.dev0`, **not** a drop-in replacement for that release.
- **Seven-day real-world beta period: PENDING, NOT STARTED.** No elapsed soak
  period is claimed. Native regression tests, CI, and isolated source probes
  are not production soak testing.
- No upstream issues, pull requests, or comments were created. Only branches
  on this fork were pushed. Human review and understanding are required before
  any future upstream submission.
- No live Home Assistant, NAS, or other repository was changed or tested.

## Independent fix branches

Each fix branch starts at the same upstream base and contains only its own
production change and native regression test change. The aggregate cherry-picks
these fixes and adds this document and beta-only verification tooling.

| Candidate | Independent branch and commit | Aggregate commit | Behavior covered |
| --- | --- | --- | --- |
| Input number bounds | [`fix/input-number-bounds-message`](https://github.com/MicrosoftAzureAaron/core/tree/fix/input-number-bounds-message), `de9efe62cb5` | `73d44f50a30` | Correct minimum/maximum labels; validation comparison unchanged |
| Input text bounds | [`fix/input-text-bounds-message`](https://github.com/MicrosoftAzureAaron/core/tree/fix/input-text-bounds-message), `49946397560` | `b4aa213f88c` | Correct labels and “less than” wording; equal text bounds remain valid |
| MQTT date overflow | [`fix/mqtt-date-overflow`](https://github.com/MicrosoftAzureAaron/core/tree/fix/mqtt-date-overflow), `2f591e2571f` | `0662073cfa1` | Log parser overflow, retain previous state, accept the next valid date |
| Radio Browser click | [`fix/radio-browser-click-error`](https://github.com/MicrosoftAzureAaron/core/tree/fix/radio-browser-click-error), `55dce7b8fc0` | `b69ccb1f974` | Translate click errors to the same `Unresolvable` error as lookup errors |
| DLNA DMS discovery | [`fix/dlna-dms-discovery-identity`](https://github.com/MicrosoftAzureAaron/core/tree/fix/dlna-dms-discovery-identity), `80332b1d666` | `c7e9b71562c` | Select either of two servers sharing a hostname |
| DLNA DMR discovery | [`fix/dlna-dmr-discovery-identity`](https://github.com/MicrosoftAzureAaron/core/tree/fix/dlna-dmr-discovery-identity), `bbceb643c52` | `fb016ad024e` | Select either of two renderers sharing a friendly name |
| Broadlink MAC input | [`fix/broadlink-mac-separators`](https://github.com/MicrosoftAzureAaron/core/tree/fix/broadlink-mac-separators), `e90faa3c196` | `b20d6b358cd` | Reject arbitrary/mixed separators and whitespace while preserving conventional supported formats |

DLNA choices now use existing USN/UDN identities rather than hostname/name.
Labels include the discovery URL to distinguish ports or endpoints. Stored
entry identities, existing entry data, SSDP parsing, and manual URL behavior
are unchanged. A discovery form already open during a code replacement would
need to be reopened.

Radio Browser still performs the click and still fails resolution on a click
error. It does not silently ignore the error, retry it, or change playback
semantics into best-effort analytics.

Broadlink's intentional validation tightening rejects strings such as
`a1/b2/c3/d4/e5/f6`, `a1:b2-c3:d4:e5:f6`, and `a1b2.c3d4-e5f6`.
Compact hexadecimal, uniform octet colons/hyphens, and uniform four-digit
group dots/hyphens remain supported.

## Deferred and duplicate evidence

| Candidate or related result | Evidence and decision |
| --- | --- |
| Lyric initial zero readings | Exact active duplicate: [#199658 — Fix missing Honeywell Lyric sensors when a reading is 0](https://github.com/home-assistant/core/pull/199658). Its changed files and proposal cover the same four sensor suitability checks and regression tests. **Deferred; no Lyric changes or duplicate branch.** The bug is still present in the base, not already fixed. |
| Input bounds | [#173207 — Fix except syntax, validation errors, and typos](https://github.com/home-assistant/core/pull/173207) includes these same bounds messages but is closed and unmerged (`mergedAt: null`). The current base still has both reversed messages. The independent small fixes here do not revive its unrelated changes. |
| Broadlink helper annotations | [#198812 — Add missing type annotations in broadlink helpers](https://github.com/home-assistant/core/pull/198812) merged December 17, 2026. It changes annotations, not separator acceptance; the malformed-input behavior remains reproducible. |
| Radio Browser guidance | [#184059 — Bump radios to 1.0.0](https://github.com/home-assistant/core/pull/184059) states `RadioBrowserError` covers library errors. Existing lookup handling and successful-click test establish the local error contract. No inspected guidance requires ignoring click errors. |
| DLNA DMS auto-detection issue | [#84481 — DNLA Server: Auto detect issues](https://github.com/home-assistant/core/issues/84481) concerns IPv6 selection and the displayed list, not the demonstrated hostname-key collision. It is not treated as an exact duplicate. |

Bounded GitHub issue/PR searches were performed without search retry loops.
Searches cover open and closed items unless constrained otherwise. At most
eight results per query were returned; broad queries are **not** proof that
no other duplicate exists. The exact Lyric PR and relevant historical PRs
were inspected separately.

All queries below were prefixed with `repo:home-assistant/core`:

| Query suffix | Total matches |
| --- | ---: |
| `input_number "maximum" "minimum" in:title` | 0 |
| `input_text "min" "max" in:title` | 3 |
| `lyric "zero"` | 13 |
| `mqtt date OverflowError` | 1 |
| `radio_browser station_click` | 2 |
| `dlna_dms discovery collision` | 1 |
| `dlna_dmr "same name"` | 16 |
| `broadlink "mac" "separator"` | 0 |
| `input_number "greater than"` | 4 |
| `input_text "greater than"` | 2 |
| `is:pr dlna_dms in:title discovery` | 1 |
| `is:pr dlna_dmr in:title discovery` | 5 |
| `is:pr broadlink in:title MAC` | 4 |
| `is:pr radio browser click` | 12 |
| `is:pr mqtt date year` | 14 |
| `dlna_dms hostname` | 18 |
| `dlna_dmr "friendly name" in:title` | 0 |
| `broadlink "mac_address" "validation"` | 3 |

## Local Windows verification

Local checkout:
`C:\LABS\homeassistant mangement\home network\ha-core-beta`

Environment: Windows, CPython `3.14.11`, uv `0.11.7`.
Only the checkout's own `.venv` was created; other project environments were
not used or changed.

### Initial native test attempt, before installing dependencies

Run from the checkout:

```powershell
python -m pytest -q tests\components\input_number tests\components\input_text tests\components\lyric tests\components\mqtt\test_date.py tests\components\radio_browser tests\components\dlna_dms tests\components\dlna_dmr tests\components\broadlink
```

Result: **blocked before collection**, exit `4`,
`ModuleNotFoundError: No module named 'httpx2'`.

Repository setup was then attempted:

```powershell
& 'C:\Program Files\Git\bin\bash.exe' script/setup
uv venv --python 3.14.11 .venv
$env:VIRTUAL_ENV = Join-Path $PWD '.venv'
& 'C:\Program Files\Git\bin\bash.exe' script/setup
```

The first attempt could not find the pinned Python `3.14.10`; the explicit
`3.14.11` virtual environment succeeded. Setup then failed downloading
build requirements due to a `files.pythonhosted.org` TLS handshake failure.
Retrying with native TLS also failed.

An alternate system-pip/configured-mirror attempt downloaded wheels but
could not resolve a Windows distribution for pinned `habluetooth==10.0.1`:

```powershell
python -m pip --python .venv\Scripts\python.exe install --disable-pip-version-check --use-deprecated=legacy-resolver -e . -e packages\pytest-homeassistant -r requirements_test.txt paho-mqtt==2.1.0 async-upnp-client==0.49.2 getmac==0.9.6 radios==2.0.1 broadlink-async==1.4.1
```

No dependency pins were relaxed and no fake Home Assistant dependency modules
were installed to make native tests appear to pass. WSL is not installed;
Docker CLI is unavailable. The full native suite was therefore run in
fork CI on Linux instead, not claimed as a local Windows pass.

### Focused local source probes

These compile exact selected function bodies from this checkout (or a Git
ref), with explicit mock collaborators. They use real `probatio` schemas and
the real `python-dateutil` parser, but **do not import or start Home Assistant**.
They do not validate Home Assistant fixture setup, entity lifecycle, device
I/O, or real playback.

```powershell
python -m pip --python .venv\Scripts\python.exe install --disable-pip-version-check --use-deprecated=legacy-resolver probatio==0.13.0 python-dateutil==2.9.0.post0 pytest==9.2.0
.venv\Scripts\python.exe script\core_beta_probes.py --ref 21d22a63d3193b03a325297a79d5786f585c84c2 -v
.venv\Scripts\python.exe script\core_beta_probes.py -v
```

Results:

- Unchanged base: **7 test methods run; FAILED (failures=7, errors=8)**.
  Counts include individual subtests. The failures are the intended
  regressions, not a claim that the upstream native suite was run locally.
- Aggregate source: **7 test methods passed**.
- The real date parser independently raises `OverflowError` for
  `999999999999999999999-01-01` with `python-dateutil==2.9.0.post0`.
- All **15 changed Python files** parsed successfully with Python 3.14;
  Pylance also reported no syntax errors for the changed MQTT date module.

### Local lint

Missing Ruff and prek were obtained from their public GitHub releases at the
project-pinned versions, Ruff `0.17.7` and prek `0.6.0`, under `.devtools`
(locally ignored, not published).

```powershell
$files = @(git diff --name-only upstream/dev HEAD | Where-Object { $_ -like '*.py' })
.devtools\ruff\ruff.exe check @files
.devtools\ruff\ruff.exe format --check @files
git diff --check
$changed = @(git diff --name-only upstream/dev HEAD)
.devtools\prek\prek.exe run --files @changed
```

Results: Ruff check **passed**; Ruff format **15 files already formatted**;
`git diff --check` **passed**. Full prek **blocked installing its Ruff hook**
by the same public-index TLS handshake failure. This is not a full
mypy/pylint/prek pass.

## Native Linux regression CI

This fork-only workflow has read-only repository permissions, no secrets,
no Home Assistant configuration mounts, and no production deployment step:
[`core-beta-tests.yml`](.github/workflows/core-beta-tests.yml).

Successful first run:
<https://github.com/MicrosoftAzureAaron/core/actions/runs/51453581133>

- Tested commit: `bfa2f7f4f31` (all seven production fixes).
- Ubuntu `26.04`, CPython `3.14.10`.
- Native existing suite subsets: **474 passed, 224 warnings in 29.96s**.
- Project-pinned Ruff check: **passed**.
- Coverage collection disabled; no coverage percentage is claimed.

The workflow records exact dependency setup, recursively installs selected
integration manifest requirements, and compiles English translations.
Its native test command is:

```shell
uv run --no-sync pytest -q --no-cov -p no:sugar \
  tests/components/input_number tests/components/input_text \
  tests/components/mqtt/test_date.py tests/components/radio_browser \
  tests/components/dlna_dms tests/components/dlna_dmr \
  tests/components/broadlink
```

An additional run checks the new native regression cases against unchanged
upstream production files as a red/green control:
<https://github.com/MicrosoftAzureAaron/core/actions/runs/51454162184>.

- Tested commit: `72255cfd880`, containing the same seven production fixes
  plus the source probes and native baseline verification step.
- Fixed aggregate: **474 passed, 224 warnings in 27.60s**.
- Changed production/test files: project-pinned Ruff **passed**.
- New regression tests against unchanged upstream production source:
  **10 failed, 4 passed, 8 warnings in 1.17s**, intentionally.
- JUnit verification confirmed exactly **14 tests, 10 failures, 0 errors**.
  The workflow fails unless the expected baseline failures occur.
- Overall workflow conclusion: **success**. The baseline failures are the
  red control, not unresolved failures in the fixed aggregate.

The 10 expected native baseline failures cover both bounds messages, the
overflowing date payload, both Radio Browser click exception classes, either
DMS same-host selection, either DMR same-name selection, and malformed
Broadlink MAC input. The four passing control cases cover ordinary invalid
date strings and the already-handled Radio Browser lookup exceptions.

## Pending seven-day isolated beta plan

No beta instance has been deployed. Before starting a real seven-day period:

1. A human must review the seven independent changes and the CI results.
2. Use a disposable, isolated non-production Home Assistant instance and
   synthetic configuration. Do not copy production secrets or attach
   production configuration volumes.
3. Record the exact tested aggregate commit, start time, end time, and
   observations; restart the period if the tested code changes.
4. Validate bounds errors, malformed then valid MQTT dates, mocked Radio
   Browser errors, both same-host DMS choices, both same-name DMR choices,
   and supported/rejected Broadlink MAC formats.
5. Any optional real device or cloud tests require a separately approved,
   non-production setup. CI mocks do not establish device interoperability
   or network behavior.
6. Only after a genuinely completed seven-day period and human approval
   consider preparing upstream PRs. None are authorized or opened here.
