# Customer Demand, Business Opportunity and Customer Experience Analysis Using Conversational Data

**Company:** Recommend.my  
**Duration:** Four weeks  
**Study period:** December 2023–November 2026  
**Methodology:** CRISP-DM

## 1. Background and problem statement
Recommend.my receives service enquiries, bookings, follow-ups and complaints through WATI. The company focuses on Klang Valley and is expanding into Penang, Johor and other states. Unstructured conversations contain demand and customer experience information not fully captured by structured request records. Integrating these sources can identify existing service performance gaps, new service opportunities and recurring customer needs. WATI demand reflects channel exposure, not the entire Malaysian market.

## 2. Aim and objectives
**Objective 01 — Analyse existing service demand, fulfilment and geographical expansion opportunities.** Analyse customer enquiries, submitted requests, fulfilment and success across existing service categories and states, supported by SP quotation participation, to identify performance gaps and potential geographical expansion opportunities.

**Objective 02 — Discover and evaluate potential new service opportunities.** Identify, group and quantify enquiries for services outside the existing catalogue, analyse overall and state-level demand patterns over time, and evaluate external market interest using Google keyword analysis to identify potential new services and target markets.

**Objective 03 — Analyse customer needs, enquiries and service-related issues.** Categorise conversations into groups and subgroups covering complaints, job quality, enquiry types, pricing, vendor matters and knowledge base enquiries; quantify occurrences and identify customer experience improvements.

Objective 1 concerns existing services, including expansion to new states; Objective 2 concerns genuinely new services; Objective 3 concerns customer experience.

## 3. Research questions
- Which existing categories and states show high demand, low quotation fulfilment or low completion? How does observed SP participation relate to these gaps?
- Which unsupported services receive recurring enquiries nationally and regionally? How have they changed over time, and is external search interest consistent with them?
- Which customer issues and questions recur most frequently? Which knowledge base topics require review?

## 4. Scope and sources
Study window: [2023-12-01, 2026-12-01) in Asia/Kuala_Lumpur. Compare Dec 2023–Nov 2024, Dec 2024–Nov 2025 and Dec 2025–Nov 2026, monthly and quarterly trends; emphasise latest year. Include states and federal territories; retain unknown locations.
- WATI: customer, agent and bot messages, timestamps, IDs, message types, attachment metadata.
- Company database: all submitted requests, category, state, submission/quotation/completion dates, SP IDs and latest quotation date; bot flag for optional source breakdown.
- Current catalogue: no new categories/subcategories introduced during study per user; check renames/removals if relevant.
- SP records and quotation history: observed participation and service locations; no reliable official active flag.
- Knowledge base: approved content for FAQ/gap comparison.
- Google Keyword Planner if accessible; otherwise Google Trends where available.

Exclude full conversion funnel, revenue forecasting, individual profiling, full attachment processing, commercial feasibility studies and compulsory dashboards.

## 5. CRISP-DM methodology
1. Business understanding: confirm definitions, objectives, geographical scope and privacy permissions.
2. Data understanding: inspect schemas, coverage, missingness, message types, languages, catalogue and quotation history.
3. Data preparation: resumable extraction, SQLite, deduplication, standardisation, provisional 72-hour sessions, text cleaning and pseudonymisation.
4. Modelling and analysis: multilingual rules, semantic matching, multi-label classification and structured extraction; aggregate three objectives.
5. Evaluation: manually review representative samples, assess extraction accuracy, grouping sensitivity, linkage and metric reconciliation.
6. Deployment: reproducible scripts, analytical tables, charts and final presentation; optional future reuse.

## 6. Analysis design
### Objective 1
Produce category/state/period tables containing WATI distinct enquiries, all submitted requests, fulfilled requests, completed requests, fulfilment and success rates, and distinct quoting SPs. Keep WATI and all-channel populations separate; no conversion ratio between them. Optional bot source breakdown. Analyse regional demand growth and coverage evidence. Historical quoting SP counts use quotation events within each period; recent participation uses a provisional 90-day lookback. Low quoting participation is not proof of unavailable SPs or cause of low fulfilment.

### Objective 2
Extract customer service enquiries, compare against catalogue, review uncertain matches, group genuinely unsupported services. Rank overall counts, unique customers and trends, then analyse every candidate by state (including regionally strong candidates outside national top ranks). Compare external search evidence at state level when available, otherwise nationally. Recommend candidates and target markets for investigation, not guaranteed viable businesses. Existing services unavailable in a state belong to Objective 1.

### Objective 3
Use multi-label groups and data-driven subgroups: complaint, job quality, enquiry type, price, vendor and knowledge base. Count distinct issue/enquiry occurrences per subgroup, not a separate vendor-number metric. Compare historical patterns and review FAQs against approved knowledge base content. Distinguish customer-reported issues from verified facts.

## 7. Tools and implementation
Python, SQLite, SQL, pandas, scikit-learn, multilingual sentence embeddings and optional local LLM; choose after benchmarking. MySQL Workbench is the existing database access application; verify engine and schema. Text-first processing, preserve attachment metadata; selective local transcription/OCR only if justified. No paid NLP API budget. Store one session per row, preserve raw JSON and extract multiple distinct demands/issues into child tables.

## 8. Deliverables and schedule
Week 1: extraction, audit, grouping and database inspection. Week 2: NLP pilot, validation and Objective 1. Week 3: Objectives 2 and 3, historical analysis. Week 4: reconciliation, visualisations, recommendations and presentation. Deliver reproducible scripts, SQLite analytical data, summary tables, validation notes, charts and presentation. Dashboard and automated future reporting are optional.

## 9. Evaluation and limitations
Measure data coverage, duplicates, unknown locations, linkage confidence, extraction precision/recall/F1 where feasible, and manual agreement. Compare session gaps and SP activity thresholds. Account for pending requests and unequal outcome follow-up; compare mature cohorts or fixed observation windows. Document missing data, channel bias, catalogue uncertainty, model limitations, hardware constraints and keyword availability. If full NLP processing is infeasible, use a documented representative sample and do not present sample counts as population totals.

## 10. Privacy and business value
Use authorised read-only access, minimise personal data, pseudonymise identifiers, restrict local storage, exclude secrets and raw data from version control, and obtain approval for any external transfer. Findings should support SP recruitment/coverage investigation, new service prioritisation and customer experience/knowledge base improvement.

## 11. Conclusion
The project integrates conversational demand with verified operational outcomes and external market evidence. Its three distinct objectives support existing-service improvement, new-service discovery and customer experience improvement within a four-week scope.
