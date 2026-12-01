# Project Progress Tracker

> Tracking aid only. This file does not override the four authoritative project documents, the approved directory tree, phase order, or Gate decisions.
> Last updated: 2026-12-02
> Source of this snapshot: the audit report supplied in the project conversation. The figures below are recorded as reported and are not independently re-verified by this commit.

## 1. Authoritative baseline

The following documents remain authoritative and must not be changed without explicit approval:

1. `README.md`
2. `docs/PROJECT_SPECIFICATION.md`
3. `docs/PHASE_0_DECISION_REGISTER.md`
4. `docs/ROADMAP.md`

Approved target tree: 167 files and 46 directories. This is a phased target, not an instruction to create all missing paths immediately. File creation must follow the approved documents, phase sequence, and Gate decisions.

## 2. Latest reported audit snapshot

- Audit branch: `audit/current-baseline-alignment-2026-12-01`
- Reported audit commit: `81cda343643c7b3c0287aea7bec3285bcd49b0c9`
- Reported baseline commit: `c6b8a708167273d364856e37fa5e1deec91ba27b`
- Reported tree SHA: `0ebb0ff507766c9f6448dcf947020250a3eea2e3`
- Reported branch inventory: 33 branches total; 17 working branches and 15 archives were specifically audited.
- Reported working-branch path alignment: 17/17.
- Reported archive content review: 15/15.
- Reported authoritative-document SHA alignment against `main`: 4/4.
- Reported Probe file SHA alignment against `main`: `scripts/probe_mt5.py` matched.
- Reported current `main` inventory: 6 files and 2 directories; all 6 existing files were reported as matching target paths.
- Reported historical archive handling: 10 archives had historical snapshots at tip; 5 were recoverable through first-parent history. Older inconsistent snapshots remain historical and must not replace the current baseline.
- Reported duplicate check: root-level archived `probe_mt5_v1.py` had the same file content as current `scripts/probe_mt5.py`; the difference was path, not content.

## 3. Pull request status (as reported)

- PR #15: open and Draft; contains the audit-report update. It has not been merged into `main`. Do not merge without explicit user approval.
- PR #3 and PR #12: open Drafts, reported with no file diff against `main`; do not merge or close without explicit approval.
- No other PR status is asserted by this tracker.

## 4. Phase and Gate status (as reported)

- Gate 0A: open; 5 decisions remain open.
- Gate 0B: open; 10 decisions remain open.
- Probe: 12 static risks/gaps were previously recorded.
- Automated test reruns and live MT5 verification were not part of the reported latest audit.
- Phase 1 and later implementation work must follow the four authoritative documents and Gate approvals.

## 5. Remaining work

1. Re-read the current four authoritative documents and confirm their current SHAs before making project changes.
2. Review PR #15 and its checks; obtain explicit approval before merging.
3. Resolve the 5 open Gate 0A decisions through the project's decision process.
4. Resolve the 10 open Gate 0B decisions through the project's decision process.
5. Reassess all 12 recorded Probe risks/gaps against current source; distinguish static findings from runtime findings.
6. Run the required automated tests and MT5 integration checks when the documented prerequisites and Gate conditions permit.
7. Create or modify target-tree files only when authorized by the approved phase/Gate sequence.
8. Perform final document, tree, branch, CI, and integration verification; report evidence and unresolved items.

## 6. Working rules

- Do not start unrelated features or scope.
- Do not modify the four authoritative documents, `main`, archive branches, or unrelated PRs without explicit approval.
- Do not delete, merge, or rewrite branches based only on historical audit summaries.
- Do not treat branch/path alignment as product completion.
- Do not claim 100% project completion from an audit-only result.
- Reuse verified SHAs and prior evidence; re-check only when the relevant ref or files have changed.
- Every future update must record: date, branch, commit SHA, changed paths, checks run, results, blockers, and next action.
