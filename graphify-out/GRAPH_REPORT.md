# Graph Report - v2-beta  (2026-12-25)

## Corpus Check
- 88 files · ~101,355 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1256 nodes · 2480 edges · 77 communities (40 shown, 37 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 177 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Resource reader & topics
- Resource quality & search
- Analyzer API & view
- Resume extraction & normalization
- LLM client & config
- PDF roadmap export
- Analyzer & GitHub tests
- Analyzer UI flow
- Docs app & visibility
- GitHub auth & rate limits
- Passport API & model
- Analyzer & normalizer tests
- Web views & waitlist
- Taxonomy signals & cache
- Marketing site pages
- Docs models & sections
- Shared UI helpers
- TutMesh tracker UI
- Resource seeding & YouTube
- Token hashing & recruiter tests
- GitHub profile analysis
- Roadmap & multi-job builder
- Scoring engine & tests
- Resource discovery service
- Docs overview & access control
- Media tracking & roadmap JS
- Recruiter dashboard & requests
- Taxonomy models & link checks
- Passport API tests
- Recruiter models & shortlist
- Core app page templates
- Proof & recruiter templates
- Quiz, passport & recruiter tests
- Supabase keep-alive
- Database migrations & config
- Quiz UI flow
- PDF & topic tests
- Resource admin & syllabus
- Multi-job aggregation tests
- Learning resource model
- Passport dashboard requests
- Candidate consent API tests
- History page UI
- GitHub parsing tests
- Keyless video discovery tests
- Score level tests
- Privacy headers middleware
- Verified score floor
- Vercel deployment config
- Homepage isometric art

## God Nodes (most connected - your core abstractions)
1. `Skill` - 28 edges
2. `score()` - 24 edges
3. `Passport` - 22 edges
4. `PassportTests` - 21 edges
5. `DocsVisibilityConfig` - 18 edges
6. `LearningResource` - 18 edges
7. `get_index()` - 17 edges
8. `safe_get()` - 16 edges
9. `FetchError` - 15 edges
10. `score_youtube_playlist()` - 15 edges

## Surprising Connections (you probably didn't know these)
- `Self-Reported Progress Snapshot` --semantically_similar_to--> `Goal Proof Panel`  [INFERRED] [semantically similar]
  passport/templates/passport/public.html → recruiter/templates/recruiter/candidate.html
- `Blind Screening Board` --semantically_similar_to--> `Recruiter Verified-Candidate Dashboard`  [INFERRED] [semantically similar]
  passport/templates/passport/screening.html → recruiter/templates/recruiter/dashboard.html
- `_verify()` --uses--> `FetchError`  [INFERRED]
  resources/blogs.py → analyzer/net.py
- `topics_for_skill()` --uses--> `FetchError`  [INFERRED]
  resources/topics.py → analyzer/net.py
- `Command` --uses--> `Skill`  [INFERRED]
  resources/management/commands/seed_resources.py → taxonomy/models.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Docs Admin Console (overview/sections/team/visibility screens)** — docs_templates_docs_admin_base_admin, docs_templates_docs_admin_panel, docs_templates_docs_admin_sections, docs_templates_docs_admin_team, docs_templates_docs_admin_visibility [EXTRACTED 1.00]
- **Scheduled Docs Visibility State Flow** — docs_visibility_access_control, docs_templates_docs_expired, docs_templates_docs_scheduled, docs_templates_docs_unavailable, docs_templates_docs_public [INFERRED 0.85]
- **Blind screening to consent-gated contact flow** — passport_templates_passport_screening_screening_board, passport_templates_passport_screening_identity_withholding, recruiter_templates_recruiter_dashboard_candidate_dashboard, recruiter_templates_recruiter_candidate_candidate_evidence_page, recruiter_templates_recruiter_candidate_contact_request_flow [INFERRED 0.85]
- **Privacy-preserving processing guarantees** — web_templates_web_privacy_in_memory_resume_processing, web_templates_web_privacy_pii_redaction, web_templates_web_index_ondevice_ocr, web_templates_web_history_browser_local_storage [INFERRED 0.85]
- **Verified evidence kept separate from self-reported progress** — passport_templates_passport_public_verified_skill_ledger, passport_templates_passport_public_progress_snapshot, recruiter_templates_recruiter_candidate_goal_proof_panel [INFERRED 0.85]
- **Verified Proof Evidence Chain (claim -> assess -> verify -> share)** — web_templates_web_quiz, web_templates_web_quiz_server_grading, web_templates_web_site_verification, web_templates_web_site_passport, web_templates_web_site_method_evidence_states [INFERRED 0.85]
- **Assess -> Score -> Plan -> Track Career Intelligence Flow** — web_templates_web_site_home, web_templates_web_result, web_templates_web_roadmap, web_templates_web_site_product, web_templates_web_site_method, web_templates_web_tutmesh [INFERRED 0.85]
- **Privacy-First Data Boundary as a Repeated Site Claim** — web_templates_web_site_product_privacy_architecture, web_templates_web_site_about_principles, web_templates_web_tutmesh_local_tracking, web_templates_web_site_terms_acceptable_use, web_templates_web_site_method_score_disclaimer [INFERRED 0.75]

## Communities (77 total, 37 thin omitted)

### Community 0 - "Resource reader & topics"
Cohesion: 0.06
Nodes (38): detect_login_wall(), extract_job_page(), from_jsonld(), from_main_content(), html_to_text(), _is_job_posting(), _iter_jsonld(), JobPage (+30 more)

### Community 1 - "Resource quality & search"
Cohesion: 0.06
Nodes (27): discover_articles(), _verify(), clamp(), domain_of(), domain_trust(), duplication_ratio(), looks_paywalled(), recency_factor() (+19 more)

### Community 2 - "Analyzer API & view"
Cohesion: 0.09
Nodes (26): Command, QuizQuestion, Meta, analyze(), analyze_enrich(), analyze_github(), analyze_multi(), _apply_verified() (+18 more)

### Community 3 - "Resume extraction & normalization"
Cohesion: 0.07
Nodes (30): analyze_job_text(), analyze_resume_text(), _cache_enabled(), _cache_get(), _cache_put(), _cacheable_profile(), _fingerprint(), _norm_skill_list() (+22 more)

### Community 4 - "LLM client & config"
Cohesion: 0.05
Nodes (18): _call(), _client(), extract_job(), extract_profile(), JobExtraction, llm_configured(), LLMUnavailable, _parse() (+10 more)

### Community 5 - "PDF roadmap export"
Cohesion: 0.09
Nodes (18): _clean(), DocumentError, _docx(), extract_text(), _pdf(), build_roadmap_pdf(), CheckBox, clean() (+10 more)

### Community 6 - "Analyzer & GitHub tests"
Cohesion: 0.08
Nodes (5): ApiTests, GitHubFreeLimitTests, HealthTests, NewEndpointTests, QuizTests

### Community 7 - "Analyzer UI flow"
Cohesion: 0.11
Nodes (36): autoStatus(), buildResultsSkeleton(), busy(), debounce(), dropzone(), jobSignature(), loadGithubStatus(), parseJobText() (+28 more)

### Community 8 - "Docs app & visibility"
Cohesion: 0.08
Nodes (13): DocsSectionVersion, Meta, DocsVisibilityConfig, Meta, docs_admin_panel(), docs_admin_sections(), docs_admin_team(), docs_admin_visibility() (+5 more)

### Community 9 - "GitHub auth & rate limits"
Cohesion: 0.11
Nodes (19): callback(), can_analyze(), _cfg(), free_remaining(), login(), logout(), oauth_configured(), record_free_use() (+11 more)

### Community 10 - "Passport API & model"
Cohesion: 0.12
Nodes (21): new_public_id(), Passport, _clean_progress(), create_or_update(), detail(), _ensure_screening_id(), _font(), list_contact_requests() (+13 more)

### Community 11 - "Analyzer & normalizer tests"
Cohesion: 0.07
Nodes (9): HeuristicTests, JobPageTests, NetSafetyTests, NormalizerTests, PrivacyTests, QuickWinTests, ReaderTests, RegressionTests (+1 more)

### Community 12 - "Web views & waitlist"
Cohesion: 0.07
Nodes (11): WaitlistSignup, Meta, history(), index(), method(), passport_page(), quiz(), result() (+3 more)

### Community 13 - "Taxonomy signals & cache"
Cohesion: 0.07
Nodes (10): AnalyzerConfig, DocsConfig, PassportConfig, RecruiterConfig, ResourcesConfig, TaxonomyConfig, invalidate_index(), _skill_changed() (+2 more)

### Community 14 - "Marketing site pages"
Cohesion: 0.12
Nodes (29): web/templates/web/quiz.html - Skill Verification Quiz Page, Server-Graded Assessment: 5 Questions, 70% to Pass, 60-Second Retry Cooldown, web/templates/web/result.html - Analysis Results Page, web/templates/web/roadmap.html - Learning Roadmap Page, web/templates/web/site/about.html - About SkillMesh AI (mission, principles, phases), Product Principles: Explainable over Impressive, Privacy is Architecture, Evidence over Claims, Accessible by Default, web/templates/web/site/base.html - Marketing Site Shell (nav, footer, theme toggle), web/templates/web/site/home.html - Marketing Home / Hero Landing Page (+21 more)

### Community 15 - "Docs models & sections"
Cohesion: 0.10
Nodes (8): DocsSectionAdmin, DocsVisibilityConfigAdmin, TeamMemberAdmin, Command, DocsSection, Meta, TeamMember, Meta

### Community 16 - "Shared UI helpers"
Cohesion: 0.13
Nodes (20): csrf(), dedupeHistory(), dedupeTutmesh(), difficultyFilter(), difficultyPill(), download(), downloadRoadmapPdf(), findRoadmap() (+12 more)

### Community 17 - "TutMesh tracker UI"
Cohesion: 0.19
Nodes (26): downloadCalendar(), fmtTime(), foldLine(), icsEscape(), importFile(), importProgress(), onActivity(), parseStart() (+18 more)

### Community 18 - "Resource seeding & YouTube"
Cohesion: 0.13
Nodes (9): Command, Command, Channel, Meta, store_candidates(), discover_videos(), oembed(), parse_youtube() (+1 more)

### Community 19 - "Token hashing & recruiter tests"
Cohesion: 0.11
Nodes (5): _token_hash(), HardeningTests, make_passport(), RecruiterAccessTests, TrustLoopTests

### Community 20 - "GitHub profile analysis"
Cohesion: 0.16
Nodes (16): _analyze_repo(), analyze_user(), _api(), cached(), deps_from_manifest(), _deps_generic(), _deps_package_json(), _deps_requirements() (+8 more)

### Community 21 - "Roadmap & multi-job builder"
Cohesion: 0.13
Nodes (11): build_roadmap(), build_steps(), add(), _apply_gain(), difficulty(), _held(), _info(), phases() (+3 more)

### Community 22 - "Scoring engine & tests"
Cohesion: 0.14
Nodes (13): _clamp(), _coverage(), cross_check(), domain_fit(), education_fit(), experience_fit(), match_skill(), quick_wins() (+5 more)

### Community 23 - "Resource discovery service"
Cohesion: 0.14
Nodes (12): Command, discover_for_skill(), videos(), fallback_search_links(), grouped_resources(), resources_for_skill(), _search_item(), _terms_for() (+4 more)

### Community 24 - "Docs overview & access control"
Cohesion: 0.12
Nodes (19): base_admin.html — Docs Admin Layout, panel.html — Documentation Overview, sections.html — Manage Documentation Sections, team.html — Manage Team Members, visibility.html — Visibility & Access Control Settings, expired.html — Documentation Period Ended Page, public.html — SkillMesh AI Live Documentation Page, scheduled.html — Coming Soon Countdown Page (+11 more)

### Community 25 - "Media tracking & roadmap JS"
Cohesion: 0.16
Nodes (21): add(), buildReaderDoc(), createTracker(), data(), goalWidget(), loadYT(), paintGoals(), playVideo() (+13 more)

### Community 26 - "Recruiter dashboard & requests"
Cohesion: 0.17
Nodes (16): ContactRequest, Meta, candidate(), _candidate(), dashboard(), login_view(), logout_view(), _profile() (+8 more)

### Community 27 - "Taxonomy models & link checks"
Cohesion: 0.13
Nodes (5): Command, SkillAdmin, Command, Skill, Meta

### Community 29 - "Recruiter models & shortlist"
Cohesion: 0.14
Nodes (8): ContactRequestAdmin, RecruiterProfileAdmin, ShortlistAdmin, Command, RecruiterProfile, Meta, Shortlist, Meta

### Community 30 - "Core app page templates"
Cohesion: 0.14
Nodes (16): docs/base.html ? Public Docs Layout, Documentation Base Layout, web/base.html ? Career Workspace Shell, Application Shell Layout, history.html ? Saved Analyses (local-only), Browser-Local History Storage, Local Analysis History Page, index.html ? Analyzer Page (resume/GitHub + job capture) (+8 more)

### Community 31 - "Proof & recruiter templates"
Cohesion: 0.14
Nodes (14): Revoked Proof Link Notice, Passport Open Graph Preview Image, Public Skill Passport Page, Self-Reported Progress Snapshot, Verified Skill Ledger, Blind Screening Board, Recruiter Workspace Layout, Candidate Evidence Page (+6 more)

### Community 32 - "Quiz, passport & recruiter tests"
Cohesion: 0.19
Nodes (3): QuizAttempt, Meta, Migration

### Community 33 - "Supabase keep-alive"
Cohesion: 0.13
Nodes (14): jobs, ping, name, on, schedule, workflow_dispatch, permissions, contents (+6 more)

### Community 34 - "Database migrations & config"
Cohesion: 0.15
Nodes (6): Migration, Migration, Migration, Migration, Migration, Migration

### Community 35 - "Quiz UI flow"
Cohesion: 0.44
Nodes (12): backActions(), countdownButton(), init(), markVerified(), renderCooldown(), renderFailed(), renderPassed(), renderQuiz() (+4 more)

### Community 38 - "Resource admin & syllabus"
Cohesion: 0.24
Nodes (5): ChannelAdmin, LearningResourceAdmin, SkillSyllabusAdmin, SkillSyllabus, Meta

### Community 41 - "Passport dashboard requests"
Cohesion: 0.47
Nodes (7): fillProgress(), loadRequests(), refresh(), requestRow(), respond(), showPassport(), token()

### Community 43 - "History page UI"
Cohesion: 0.50
Nodes (7): deleteEntry(), firstStep(), init(), nextStepDesc(), nextStepTitle(), openAnalysis(), renderHistory()

### Community 50 - "Vercel deployment config"
Cohesion: 0.50
Nodes (3): builds, routes, version

### Community 51 - "Homepage isometric art"
Cohesion: 0.83
Nodes (3): onMove(), reset(), setTilt()

## Knowledge Gaps
- **23 isolated node(s):** `expired.html — Documentation Period Ended Page`, `scheduled.html — Coming Soon Countdown Page`, `unavailable.html — Documentation Unavailable Page`, `Anthropic SDK (>=2.6,<3)`, `Django (>=5.2,<6.0)` (+18 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 441 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **37 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `PassportTests` connect `Passport API tests` to `Passport API & model`, `Quiz, passport & recruiter tests`?**
  _High betweenness centrality (0.032) - this node is a cross-community bridge._
- **Are the 12 inferred relationships involving `Skill` (e.g. with `docs_api_stats()` and `Command`) actually correct?**
  _`Skill` has 12 INFERRED edges - model-reasoned connections that need verification._
- **What connects `expired.html — Documentation Period Ended Page`, `scheduled.html — Coming Soon Countdown Page`, `unavailable.html — Documentation Unavailable Page` to the rest of the system?**
  _23 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Resource reader & topics` be split into smaller, more focused modules?**
  _Cohesion score 0.05555555555555555 - nodes in this community are weakly interconnected._
- **Why does `FrameAndTopicsTests` connect `PDF & topic tests` to `Analyzer & normalizer tests`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
- **Are the 16 inferred relationships involving `Passport` (e.g. with `PassportTests` and `create_or_update()`) actually correct?**
  _`Passport` has 16 INFERRED edges - model-reasoned connections that need verification._
- **Should `Resource quality & search` be split into smaller, more focused modules?**
  _Cohesion score 0.06312098188194039 - nodes in this community are weakly interconnected._