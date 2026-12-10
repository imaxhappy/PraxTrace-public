# Agent workflow

## Choose the lightest useful analysis

Keep the registration and evidence rules below. Identify the objective, intended reader and next action. Use `python -m praxtrace methods` to list guidance. Choose L0 for direct answers, L1 for factual investigation, L2 for complex mechanisms or L3 for design and decisions. Raise risk independently. For instance, `python -m praxtrace methods --level L1 --risk high` adds challenge and review guidance. Select individual methods with repeated `--include`. Skip irrelevant steps and revisit evidence when explanation or review exposes a gap.

For work that benefits from linked review notes, use the optional execution record assessment described below. Keep observations and approvals attributable. Leave simple answers brief. No report layout or numeric quality score is required.

## Archive each authorized question

Use `python -m praxtrace library` from the host workspace. Register each question before investigation, including quick replies. Give each follow-up, correction or decision its own stable ID and link the earlier case. Search before collecting more evidence. Check dates, versions, conflicts and later corrections. Keep reusable findings pending host review.

For analysis-only requests, leave business inputs untouched. Keep sanitized records only under standing host permission. An explicit no-save or no-write request overrides archiving. Record any redactions or omissions. Never copy credentials, personal identifiers or restricted raw data. If storage is prohibited or fails, disclose the gap. Only the host can observe incoming and sent messages.

1. On first use run `library refresh --scan outputs` for existing case roots. Use repeated flags for multiple roots.
2. Run `library begin --folder outputs --id q1 --scope demo --question "Which option applies?" --query option`. Read prior matches. For a later turn use a new ID and `--parent q1 --kind follow_up`, `correction`, `decision` or `rerun`. Record decisions and their exact scope in the linked answer.
3. Store the full permitted final reply as UTF-8 Markdown. Capture separate attachments with `cases capture`. For complex work attach the execution record to R1, validate and seal before closing. Preserve source versions, dates and limitations in a claim review. Extract each reusable business statement into a scoped claim. Record a transferable method or a reason to skip it.
4. Run `library close --case outputs/q1/case.json --answer outputs/q1/answer.md --summary "Checked the applicable version" --review outputs/q1/review.json --method "Compare defaults with overrides"`. Use `--no-review REASON` only for questions without factual claims. Use `--no-method REASON` when appropriate. Mark incomplete work `--status partial` or `blocked`. Send the captured wording. Reconcile actual receipts separately. Preserve revisions.
5. Inspect `.local/praxtrace-library/index.md` and its review queue. Use `library find option` for recall and `library find --source evidence/version.json` to locate dependent claims. Run `library refresh` after legacy commands or external edits. Host integrations must invoke these steps for coverage. Compare an authorized JSON array such as `[{"case_id":"q1"}]` with `library coverage --turns turns.json`. Include an optional sent_sha256 per turn to compare exact reply bytes. Gaps return exit code 1. This check leaves delivery and approval unchanged.

1. Understand the requested decision, scope, object grain, time window and output.
2. Inspect only the relevant source directory and known health/version metadata. Keep availability, applicability and freshness separate. Do not connect to every source merely to fill a form.
3. Register a case. For complex work, create execution.json with an analysis_brief: version=1, positive revision, decision, risk, evidence_plan, stop_condition, revision_reason, and sources. Each source has source_id, kind, availability (available/not_configured/inaccessible/unknown), applicability (matched/mismatch/unknown), freshness (current/stale/unknown), and note. Reuse request/scope/tasks/routes rather than duplicating them.
4. Run plan checks with --require-case --require-brief. Select tools after the brief; revise the brief when evidence changes scope or interpretation. Simple questions remain lightweight.
5. Gather scoped evidence. Distinguish code implementation, deployed versions, configuration snapshots, observed data, documented intent and inference. Failed queries are not zero results; a request record is not necessarily a user action. Use only host-authorized read-only access.
6. Verify references, arithmetic, scope and counterexamples. Program checks validate structure; the agent must inspect meaning. A correct citation can still support an incorrect claim.
7. Deliver conclusions, explanations, limitations and actionable recommendations. Mark partial/unknown outcomes honestly. Keep personal data and credentials out of evidence summaries.
8. Capture the report, seal execution, and finish the case. Delivery and approval are independent. Do not invent receipts. Keep prior snapshots.
9. Reuse evidence only within its version, scope and freshness. Source changes request review, not an automatic declaration that a claim is false. Revalidation currently requires explicit agent action.
10. Record reusable methods separately from host business facts. Do not promote speculative conclusions into approved knowledge.

Optional upstreams: CodeGraph for code relations; codebase-reverse for coverage; Reversa for specifications; DDS for citation fidelity; SDD-Pro for database objects; DeepWiki-Open for repository maps; RAGFlow for retrieval experiments. Inspect pinned resources and licenses, record actual usage stages, and fall back explicitly when unavailable. They are not required for core package operation.

## Registration and semantic review

For complex tasks, register after lightweight source inspection and run plan checks before main queries or broad code tracing. If registration occurs later, record its actual time and the omitted timing interval. Revise the brief when evidence changes the decision or scope.

Use the supported intents describe, explain, effect, design, inventory and change. Diagnosis generally maps to explain and solution proposals to design. Correct invalid intent values by preserving the requested purpose. Keep actionable recommendations linked to explain, effect and design tasks through actions, metrics and conditions. The agent must review intent against the original question and final recommendations.

Use command help and the installed package template for supported arguments and fields. Complete the execution record and measured timing, run delivery checks, capture the report, seal execution, then run the complete case check. Check the actual sealed revision. Preserve earlier snapshots when recording a correction. An integrated entry with automatic timing, idempotent retries and recovery is planned.

Keep reusable methods, host mappings and case observations in their respective maintenance locations. Reuse only within declared scope and version, and record actual adoption and validation. Planned method selection and lifecycle automation are described in the roadmap.

## Host handoff and recovery

Register each authorized turn under a stable ID. Read its parent even when wording differs. Follow decisions and corrections through the latest relevant turn. A correction hides the earlier case from the catalog candidate list pending review. Search preserves history and flags review reasons. Recheck affected claims individually. Record intent and approval separately.

Snapshot the permitted full answer and attachments before sending. Reconcile host receipts after sending. Preserve changed wording as a linked revision. Compare the catalog with an independently supplied eligible turn list using coverage. Report coverage as unknown when the list is unavailable.

Run `library locate --scan outputs --backup backups` to find renamed or missing originals and snapshots by digest. Repeat either flag as needed. Limit backup roots to authorized folders. This command only reads files. Pass the case, artifact and matching copy to `library restore`. Supply `--original` for a source. Preview first, then use `--apply` and refresh. Keep unmatched files and missing receipts open.

## Optional assessment fields


Omit `assessment` for ordinary work. Existing schema version 1 checks still apply. To opt in, supply an object with nonempty text fields `objective` and `audience`. Each optional collection below is an array of objects. Each row carries one existing `task_id` linking back to the task and its evidence. The listed fields take nonempty text.

| Collection | Fields | Additional conditions |
|---|---|---|
| assumptions | basis, recheck | State the premise and invalidation trigger |
| decisions | options, reason, reconsider, status | open, proposed, approved or rejected. Include authority for approved or rejected |
| scenarios | initial, event, expected, status | untested, matched or mismatch. Include observed for both tested states |
| reviews | dimension, finding, source, status | clear, gap or resolved. Include resolution when resolved |
| feedback | method, source, observation, next_step | Distinguish measured reader outcomes from predictions |

Planning may omit reviews. Delivery with assessment requires at least one review. Run the usual `praxtrace check` with the appropriate phase. Review gaps, untested scenarios and mismatches limit coverage even when the record is structurally valid. Open decisions can be the intended deliverable. Coverage does not certify accuracy, authorization, reader understanding or readiness. The checker validates required fields and task links only. Preserve earlier revisions and evidence in the host.

Select review dimensions from accuracy, relevance, sufficiency, traceability, consistency, clarity, actionability and efficiency. Use fresh reviewers when warranted. Report observed failures, changes and remaining limits separately. No automatic feedback collection occurs.
