# Question archive and reuse

## Archive each authorized question

Use `python -m praxtrace library` from the host workspace. Register each question before investigation, including quick replies. Give each follow-up, correction or decision its own stable ID and link the earlier case. Search before collecting more evidence. Check dates, versions, conflicts and later corrections. Keep reusable findings pending host review.

For analysis-only requests, leave business inputs untouched. Keep sanitized records only under standing host permission. An explicit no-save or no-write request overrides archiving. Record any redactions or omissions. Never copy credentials, personal identifiers or restricted raw data. If storage is prohibited or fails, disclose the gap. Only the host can observe incoming and sent messages.

1. On first use run `library refresh --scan outputs` for existing case roots. Use repeated flags for multiple roots.
2. Run `library begin --folder outputs --id q1 --scope demo --question "Which option applies?" --query option`. Read prior matches. For a later turn use a new ID and `--parent q1 --kind follow_up`, `correction`, `decision` or `rerun`. Record decisions and their exact scope in the linked answer.
3. Store the full permitted final reply as UTF-8 Markdown. Capture separate attachments with `cases capture`. For complex work attach the execution record to R1, validate and seal before closing. Preserve source versions, dates and limitations in a claim review. Extract each reusable business statement into a scoped claim. Record a transferable method or a reason to skip it.
4. Run `library close --case outputs/q1/case.json --answer outputs/q1/answer.md --summary "Checked the applicable version" --review outputs/q1/review.json --method "Compare defaults with overrides"`. Use `--no-review REASON` only for questions without factual claims. Use `--no-method REASON` when appropriate. Mark incomplete work `--status partial` or `blocked`. Send the captured wording. Reconcile actual receipts separately. Preserve revisions.
5. Inspect `.local/praxtrace-library/index.md` and its review queue. Use `library find option` for recall and `library find --source evidence/version.json` to locate dependent claims. Run `library refresh` after legacy commands or external edits. Host integrations must invoke these steps for coverage. Compare an authorized JSON array such as `[{"case_id":"q1"}]` with `library coverage --turns turns.json`. Include an optional sent_sha256 per turn to compare exact reply bytes. Gaps return exit code 1. This check leaves delivery and approval unchanged.

## What survives a conversation

| Asset | Record | Reuse check |
| --- | --- | --- |
| Question | Case ID, sanitized wording, scope, tags and parent relation | Follow corrections and compare intent |
| Delivery | Immutable reply bytes, hashes, versioned attachments, receipt state | Compare the sent message with the saved version |
| Evidence | Claim sources with workspace paths and SHA-256, optional execution record | Check version, runtime environment and observation date |
| Business knowledge | Searchable candidate per reviewed claim with status and scope | Require explicit host approval before updating a durable rule |
| Method | Learning decision and validation context | Test transfer before marking applied |

The agent extracts meaning. The package validates references and builds a local catalog. A successful close records a ready reply. Delivery, agreement with the conclusion and approval of a durable rule require separate evidence. Store approved rules in the host knowledge base. Record their path and approval basis in a host-layer applied learning entry. Record reuse with observed version and reason. Keep observations and methods separate.

## Review file example

Save the authorized evidence first. Replace the placeholder with the SHA-256 of its exact bytes. Give each claim a stable ID. Use supported, partial, conflict or unknown. Include the revision or query definition, environment and relevant locator in the evidence. Never use the reply as its own proof.

```json
{"schema_version":1,"claims":[{"id":"C1","statement":"The sample uses a regional override.","scope":"Demo build 3","as_of":"2026-01-10","checked_at":"2026-01-10T12:00:00Z","status":"supported","review_note":"Compared the override with the shipped default.","sources":[{"path":"evidence/version.json","sha256":"REPLACE_WITH_DIGEST"}]}]}
```

## Maintenance and recovery

- Use a dedicated case folder per question. Repeating the same begin or close is safe. Keep stable IDs across retries. After interruption retry with the same bytes. Verify no writer is active before removing a stale writing directory. Serialize older commands with archive writes. Keep inputs and snapshots in the same folder for relative links. Snapshot creation uses a temporary file and a same-directory hard link for exclusive publication, then removes the temporary name. Use a filesystem supporting hard links.
- The catalog remembers scan roots in roots.json and rebuilds from cases. Keep the catalog private. Scan only authorized folders. Invalid cases stay visible for repair and are excluded from ordinary search. Read the review queue for corrections, missing replies and unresolved claims. Search indexes sanitized claim and case metadata. Raw evidence bodies remain in their source files.
- Run `library refresh --scan outputs` to inventory history. Check the JSON issues and orphan candidates. For a missing snapshot try `library restore --case outputs/q1/case.json --artifact A1 --from-file backups/report.md`. Preview checks the recorded hash. Repeat with `--apply` to restore missing bytes. Add `--original` to recover the original source against its separate hash. Rebased Markdown may differ. Keep unmatched or unavailable records open. Never fabricate earlier answers or receipts.
- Use `ops import-report` for inspected unregistered reports and `ops reconcile` for supported host receipts. Refresh afterward. Compare registered IDs with an authorized host turn list to measure missed questions. A catalog alone cannot count unseen messages.
- Source impact lookup matches recorded paths exactly, including invalid cases. Changed files require new review. Deployment changes, external configuration and elapsed observation windows need agent checks even when file hashes match. Create a linked rerun with fresh evidence. A correction flags its parent for review and preserves the earlier answer.
- Treat the JSON index as derived data. If an index write fails after saving a case, repeat refresh. Inspect issue counts even on successful commands. Existing cases retain their original schema. Older reports without a full reply remain marked unconfirmed.

## Host handoff and recovery

Register each authorized turn under a stable ID. Read its parent even when wording differs. Follow decisions and corrections through the latest relevant turn. A correction hides the earlier case from the catalog candidate list pending review. Search preserves history and flags review reasons. Recheck affected claims individually. Record intent and approval separately.

Snapshot the permitted full answer and attachments before sending. Reconcile host receipts after sending. Preserve changed wording as a linked revision. Compare the catalog with an independently supplied eligible turn list using coverage. Report coverage as unknown when the list is unavailable.

Run `library locate --scan outputs --backup backups` to find renamed or missing originals and snapshots by digest. Repeat either flag as needed. Limit backup roots to authorized folders. This command only reads files. Pass the case, artifact and matching copy to `library restore`. Supply `--original` for a source. Preview first, then use `--apply` and refresh. Keep unmatched files and missing receipts open.
