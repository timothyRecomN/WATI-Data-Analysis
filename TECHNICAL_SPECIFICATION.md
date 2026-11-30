# Technical implementation specification

## Architecture
WATI API + authorised company read-only extracts + catalogue/KB/keyword inputs → immutable raw snapshots → SQLite → sessions → multilingual extraction → validated demand/issue/request tables → objective summaries → charts/presentation.
Reuse existing scripts. Inspect actual API version, pagination, IDs and schema; do not invent endpoints. Verify database engine; MySQL Workbench is a client. Use read-only credentials or approved exports, secrets in ignored environment configuration.

## Extraction
Implement pagination, timeout, bounded retries/backoff, rate-limit handling, checkpoints and error logs. Resume without duplicates. Preserve original JSON, source IDs and timestamps; stable keys/hashes. Audit coverage by month/message type. Fetch boundary context where permitted; count only in-window events. Preserve raw snapshots. Use transactions and idempotent derived upserts. Track source snapshot and extraction date.

## Session construction
Sort by timestamp and stable ID within appropriate customer/conversation identity. Prefer reliable native ticket/session IDs if validated; otherwise split at gap >=72 hours between relevant consecutive messages. Marketing/system notifications must not bridge unrelated interactions; retain raw and attach relevant context only. Preserve roles, chronological text and JSON. Cross-midnight sessions remain intact. No fixed maximum duration initially; chunk long sessions for NLP with overlap and evidence-based deduplication. Test 24/48/72/168-hour gaps. Version grouping; regroup without API extraction. Rebuild affected sessions and downstream outputs for late messages.

## Text and media
Preserve English, Chinese, Malay and code-switching. Normalise whitespace and aliases without destroying meaning. Redact personal identifiers where practical. Agent/bot context can clarify intent but unsolicited suggestions are not demand. Retain captions and attachment metadata; mark text-insufficient sessions. Assess media prevalence; optional local Whisper/OCR/PDF extraction only for material gaps and approved data. Never infer attachment contents.

## NLP
Start with multilingual catalogue aliases, location rules and intent patterns. Benchmark multilingual embeddings (BGE-M3 or smaller model) for semantic matching. Cluster unmatched demands and manually review. Multi-label issue classification and structured extraction of multiple distinct demands per session. Optional local LLM for ambiguous cases after hardware/throughput tests. No paid API calls. Treat source messages as untrusted data. Require evidence message IDs, confidence and review status. Retain unknowns. Cache by input hash and model/config version. Benchmark representative English/Chinese/Malay/mixed samples, multi-service and media cases. If throughput inadequate, prioritise rules/embeddings and documented sampling.

## Integration
Inspect request, quotation, completion, SP and catalogue tables. Map valid request/quotation rules. Extract all channels; parse extras.from_bot safely, retain unknown flags. Aggregate requests by submission cohort; outcomes as of cutoff. Avoid join multiplication: preaggregate quotations per request. Match demand/request using exact request ID when available, otherwise pseudonymous customer key plus service/time/location evidence. Phone alone insufficient; retain ambiguous/unmatched. Aggregate WATI and company counts independently before joining category/state/period. Individual linkage optional for main aggregate analysis.

## Analysis modules
1. Existing services: category/state/period demand, requests, rates, pending/unknown, historical distinct quoting SPs, recent SP snapshot, optional bot breakdown. Check maturity and coverage evidence.
2. New services: catalogue comparison, candidate grouping/review; overall ranking then state-level analysis across all candidates, trends, keyword evidence, recommendations. Existing regional gaps stay in Objective 1.
3. Customer issues: multi-label extraction, subgroup counts, trends, KB matching and reviewed gaps.

## Suggested repository structure
config/, src/ingest/, src/audit/, src/sessions/, src/nlp/, src/analysis/, src/reporting/, tests/, data/raw/, data/processed/, outputs/. Adapt to existing repo. Ignore raw data, DB files, secrets and sensitive outputs in git. Configure dates, timezone, thresholds, models and paths.

## Tests and validation
Test pagination/resume, duplicate IDs, timestamp parsing, exactly 72-hour boundary, cross-midnight/year, notification bridging, late data, multi-service extraction, repeated follow-ups, unsupported vs regional gaps, unknown state, duplicate quotations, multiple SPs, null bot flag, pending outcomes, zero denominator, historical SP recency, non-additive SP counts and keyword metric types. Reconcile source request totals and sample outcomes. Manually label representative sample; report precision/recall/F1 where feasible, errors and coverage. Record run manifest with input snapshots, config, model, counts and output paths.

## Outputs and constraints
CSV/SQLite summaries and reproducible charts; no compulsory dashboard. No raw PII in slides. Hardware, schemas, API completeness, model choice and keyword access unverified. Disclose fallback/partial coverage rather than fabricate data.
