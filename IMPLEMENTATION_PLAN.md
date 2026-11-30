# Four-week implementation plan

## Week 1 — Data foundation
Inspect repo, WATI extraction progress, schemas, permissions and hardware. Obtain approved request, quotation, SP, catalogue and KB extracts; check keyword access. Repair or implement resumable extraction, SQLite raw storage, audit and session grouping.
**Acceptance:** source mappings documented, coverage/errors reported, reproducible session sample, boundary tests, no destructive writes.

## Week 2 — NLP pilot and Objective 1
Create multilingual taxonomy/aliases; label representative sample. Benchmark rules, embeddings and optional local model; estimate full-run time. Implement multi-demand/issue extraction. Compute all-channel request outcomes and historical quoting SP participation; join aggregate WATI enquiries when ready.
**Acceptance:** reconciled request counts, reviewed NLP sample, unknown/pending handling, preliminary category/state tables.

## Week 3 — Objectives 2 and 3
Process feasible dataset; review unsupported clusters and uncertain labels. Produce overall new-service ranking then state breakdown and trends. Obtain keyword evidence or document unavailability. Produce issue subgroup counts and KB coverage review. Complete historical comparisons.
**Acceptance:** distinct counting, evidence/review status, visible unknown state, no regional gap misclassified as new service.

## Week 4 — Evaluation and presentation
Reconcile totals, review errors, grouping, SP recency and outcome maturity. Produce charts, limitations, recommendations and slides. Document rerun commands/config/snapshots.
**Acceptance:** claims traceable to outputs, verified figures, privacy checked, presentation ready.

## Priority and fallback
P0: data integrity, verified request metrics, text-first NLP, three objectives, presentation. P1: historical comparisons, regional opportunities, SP participation, keyword and KB evidence, reusable scripts. P2: optional bot comparison, timing metrics, selective media, dashboard/automation. If compute/extraction is slow, complete structured request analysis independently; use documented representative NLP sampling if necessary. Do not sacrifice validation for volume. Reserve final week for communication.

## Open technical decisions
Schema/engine, hardware, model, session threshold, valid quotation/status rules, follow-up window, SP coverage fields, keyword access and media importance. Resolve through audit/tests. Four weeks is a target, not a guarantee of full-volume processing.
