# Data dictionary and business rules
Logical schema only; map actual source columns after inspection. Normalise reporting timestamps to Asia/Kuala_Lumpur; retain original timestamps. Use stable pseudonymous identifiers and explicit null/unknown values.

## Logical tables
| Table | Grain | Key fields |
|---|---|---|
| raw_conversations | Source history snapshot/page | source_conversation_id, customer_key, payload_json, fetched_at, cursor, payload_hash |
| extraction_progress | Checkpoint | source, partition, cursor, status, updated_at |
| extraction_errors | Failed attempt | source, cursor, error_type, retry_count, timestamp |
| conversation_sessions | One session | session_id, conversation_id, customer_key, started_at, ended_at, session_date, messages_json, conversation_text, customer_text, message_count, customer_message_count, duration_seconds, grouping_version |
| service_catalogue | Category/subcategory | category_id, subcategory_id, names, aliases |
| service_requests | One request | request_id, customer_key, category_id, state, submitted_at, first_quoted_at, completed_at, status, from_bot |
| quotations | One quotation | quotation_id, request_id, sp_id, quoted_at, valid_flag |
| service_providers | One SP | sp_id, latest_quotation_at, registered_state, snapshot_at |
| sp_coverage | SP/category/area evidence | sp_id, category_id, state, evidence_type, observed_at |
| service_demands | Distinct demand | demand_id, session_id, customer_key, event_at, canonical_service, category_id, catalogue_status, intent, state, evidence_message_ids, confidence, review_status |
| request_links | Demand/request link | demand_id, request_id, method, confidence, review_status |
| customer_issues | Distinct issue per subgroup | issue_id, session_id, event_at, group, subgroup, category_id, state, evidence_message_ids, confidence, review_status |
| knowledge_base | Article/content unit | article_id, title, content, version, updated_at |
| google_keywords | Keyword/geography/time observation | keyword, service_group, geography, period, source, metric_type, value, retrieved_at |

## Counting rules
| Metric | Definition |
|---|---|
| WATI enquiries | Distinct customer service enquiries after deduplication; exclude unsolicited bot suggestions, marketing and mere follow-ups |
| Requests | Distinct valid submitted request IDs from all channels, by submission cohort |
| Fulfilled | Distinct requests with at least one valid SP quotation by cutoff |
| Success | Distinct requests completed by SP by cutoff |
| Fulfilment rate | Fulfilled / requests × 100 |
| Success rate | Success / requests × 100 |
| Bot requests | Parsed extras.from_bot is true |
| Quoting SPs | Distinct SP IDs with valid quotation events in stated period/category/state |
| Recent quoting SPs | Distinct SPs quoting within provisional 90 days of stated snapshot |
| New service enquiries | Distinct demands confirmed outside catalogue |
| Unique customers | Distinct known customer keys; report missing keys |
| Subgroup count | Distinct issue occurrences within subgroup; repeated references count once |
| Growth | (current − prior) / prior × 100; null if prior zero |

Rates use submitted requests, not WATI enquiries. Zero denominator is null. Do not add enquiries and requests as disjoint populations. Count quotation and completion independently; investigate inconsistent timestamps. Define test/deleted/invalid exclusions with source owners. Retain cancelled and pending submitted requests unless documented business rule excludes them. Report pending, unknown and outcome coverage. Compare fixed follow-up windows or mature cohorts; record cutoff. Pending is not failed.

## SP rules
No reliable official active flag. Latest quotation date supports current recency only; historical counts require historical quotation events. Test 30/90/180/365-day lookbacks. Null latest date means no recorded quotation, not proven inactive. Use actual quoted job category/state or verified service areas, not registered address alone. SPs may appear in multiple cells; recompute national unique counts. Global recent activity does not establish activity in every category/state. If only latest date exists, report global recency separately and historical participation unavailable.

## Geography and time
Use service location, not phone prefix or SP address. Standardise multilingual aliases; retain Unknown State. Do not equate all Selangor with Klang Valley. Three December–November years; quarters start in December and must be labelled. Demand/issue dates use evidence event time; requests use submission time; SP activity uses quotation time.

## Taxonomy (seed labels, refine after review)
- Complaint: no response, delay, cancellation, communication, unresolved issue.
- Job quality: workmanship, incomplete work, recurring fault, damage.
- Enquiry type: availability, booking, appointment, coverage, status.
- Price: quotation, clarification, expensive price, extra charges.
- Vendor: availability, assignment, contact, vendor questions.
- Knowledge base: procedures, policies, payment, warranty, requirements.
Multi-label totals may exceed sessions. Catalogue status: existing / new candidate / confirmed new / uncertain. KB coverage: available / partial / missing / uncertain. Review before declaring gaps.

## Required outputs
- existing_service_performance: category/state/period, enquiries, requests, fulfilled, success, rates, pending/unknown, quoting SPs, cutoff.
- new_service_overall: service/period, count, unique customers, growth, review status.
- new_service_by_state: service/state/period, same metrics.
- keyword_evidence: keyword/service/geography/time/source/metric type/value.
- customer_issue_summary: group/subgroup/period, occurrence count, distinct sessions, optional category/state.
- knowledge_base_review: question group, frequency, article, coverage, recommendation.
- data_quality_report: coverage, missingness, duplicates, validation and limitations.
Keyword Planner volume is estimated search volume; Trends is relative 0–100. Do not sum overlapping keywords or independently normalised Trends series.
