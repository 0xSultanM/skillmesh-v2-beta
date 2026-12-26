"""
Seed default documentation sections for the /docs module.

Run with: python manage.py seed_docs
"""
from django.core.management.base import BaseCommand

from docs.models import DocsSection, DocsVisibilityConfig, TeamMember


DEFAULT_SECTIONS = [
    # YC Pitch Deck sections
    {
        "title": "Problem",
        "slug": "problem",
        "category": "pitch",
        "icon": "🎯",
        "order": 1,
        "summary": "The fundamental challenge job seekers and employers face in the modern hiring landscape.",
        "content": """<h3>The Job Search Disconnect</h3>
<p>The modern job market presents a fundamental challenge: job seekers struggle to understand <em>why</em> they aren't getting hired, and even when they receive feedback, they lack clear guidance on how to improve their qualifications for specific roles.</p>

<h3>Key Pain Points</h3>
<ul>
<li><strong>No readiness assessment:</strong> Job seekers have no reliable way to evaluate their actual fit for a specific position beyond subjective guesswork.</li>
<li><strong>No actionable feedback:</strong> Rejections rarely come with specific guidance on what skills or experiences are missing.</li>
<li><strong>Unstructured learning:</strong> Even when gaps are identified, candidates don't know which resources are most relevant or how to structure their learning journey.</li>
<li><strong>Experience gap:</strong> Candidates struggle to demonstrate the practical, real-world experience that employers value most.</li>
<li><strong>Portfolio uncertainty:</strong> No clear guidance on building a portfolio that truly showcases capabilities.</li>
</ul>

<h3>Employer Challenges</h3>
<p>Employers receive applications from candidates who may have the right keywords on their resume but lack the depth of understanding or practical experience needed for the role. This creates inefficiency in the hiring process and leads to poor matches that don't serve either party.</p>

<blockquote>75% of job seekers don't understand why they're rejected. 60% of employers report candidates lack required skills despite matching keywords.</blockquote>""",
        "published": True,
    },
    {
        "title": "Solution",
        "slug": "solution",
        "category": "pitch",
        "icon": "💡",
        "order": 2,
        "summary": "AI-powered career intelligence that goes beyond matching to provide actionable development guidance.",
        "content": """<h3>SkillMesh AI: From Skill Gaps to Career Goals</h3>
<p>SkillMesh AI is an intelligent career development platform that transforms how job seekers navigate their path to employment. Rather than simply matching candidates to job descriptions, SkillMesh AI provides comprehensive career intelligence.</p>

<h3>How It Works</h3>
<ol>
<li><strong>Multi-source analysis:</strong> Upload a resume, provide a job URL (or paste text/screenshot), and optionally connect GitHub.</li>
<li><strong>AI-powered extraction:</strong> Skills are extracted from both the resume and job description using Claude AI (with rule-based fallback).</li>
<li><strong>Explainable scoring:</strong> A deterministic weighted formula generates a compatibility score (0-100) with full transparency.</li>
<li><strong>Personalized roadmap:</strong> Missing skills are mapped to a prerequisite-ordered learning plan with curated free resources.</li>
<li><strong>Progress tracking:</strong> TutMesh tracks learning progress with automatic streaks and activity heatmaps.</li>
</ol>

<h3>What Sets Us Apart</h3>
<p>We don't just tell you you're not ready — we show you <em>exactly</em> what to learn, in what order, with free resources, and track your progress. Every score is explainable. Every recommendation is traceable to evidence.</p>""",
        "published": True,
    },
    {
        "title": "Why Now",
        "slug": "why-now",
        "category": "pitch",
        "icon": "⏰",
        "order": 3,
        "summary": "Market forces converging to make skill-based career intelligence essential.",
        "content": """<h3>Market Timing</h3>
<ul>
<li><strong>Remote work globalization:</strong> Job markets are now global, increasing competition exponentially.</li>
<li><strong>AI/ML skills evolving faster than education:</strong> Traditional education can't keep pace with industry demands.</li>
<li><strong>GitHub portfolios as standard:</strong> Public code is now the primary proof of competence for developers.</li>
<li><strong>Abundant but uncurated resources:</strong> Free learning content (YouTube, docs, open-source) exists everywhere but lacks curation and structure.</li>
<li><strong>Privacy concerns at all-time high:</strong> Users demand tools that respect their data.</li>
</ul>

<h3>The Shift to Skill-Based Hiring</h3>
<p>Major employers (Google, Apple, IBM) have dropped degree requirements. The market is shifting from credential-based to skill-based evaluation — but candidates have no tools to assess their skills against real job requirements.</p>""",
        "published": True,
    },
    {
        "title": "Market Opportunity",
        "slug": "market-opportunity",
        "category": "pitch",
        "icon": "📈",
        "order": 4,
        "summary": "A $30B+ market with clear paths to capture developer-focused career intelligence.",
        "content": """<h3>Market Size</h3>
<table>
<tr><th>Segment</th><th>Size</th><th>Focus</th></tr>
<tr><td><strong>TAM</strong></td><td>$30B+</td><td>Global recruitment technology (by 2027)</td></tr>
<tr><td><strong>SAM</strong></td><td>$8B+</td><td>Career development & skill assessment tools</td></tr>
<tr><td><strong>SOM</strong></td><td>25M+ developers</td><td>Developer-focused career intelligence</td></tr>
</table>

<h3>Growth Drivers</h3>
<ul>
<li>40% of developers report skill gaps blocking career advancement</li>
<li>$400B+ spent annually on corporate training</li>
<li>Shift from degree-based to skill-based hiring across major employers</li>
<li>Rise of self-taught and bootcamp-trained developers needing validation</li>
</ul>""",
        "published": True,
    },
    {
        "title": "Business Model",
        "slug": "business-model",
        "category": "pitch",
        "icon": "💰",
        "order": 5,
        "summary": "Freemium model with clear paths to monetization through Pro, Enterprise, and Recruiter tiers.",
        "content": """<h3>Revenue Streams</h3>
<table>
<tr><th>Stream</th><th>Model</th><th>Pricing</th><th>Status</th></tr>
<tr><td>Freemium</td><td>Free basic analysis</td><td>$0</td><td>✅ Live</td></tr>
<tr><td>Pro Tier</td><td>Unlimited analyses, advanced insights</td><td>$9.99/mo</td><td>🚧 Planned</td></tr>
<tr><td>Team/Enterprise</td><td>Bulk licenses, API access, custom integrations</td><td>Custom</td><td>📋 Future</td></tr>
<tr><td>Recruiter Tools</td><td>Candidate readiness reports, skill verification</td><td>$49/mo per recruiter</td><td>📋 Future</td></tr>
</table>

<h3>Current Focus</h3>
<p>User acquisition via free tier with zero friction (no registration required). Validate retention and engagement metrics, then layer monetization on top of proven value.</p>""",
        "published": True,
    },
    {
        "title": "Traction",
        "slug": "traction",
        "category": "pitch",
        "icon": "🚀",
        "order": 6,
        "summary": "Fully functional MVP with comprehensive test coverage and production-ready architecture.",
        "live_data_source": "user_metrics",
        "content": """<h3>Development Status</h3>
<p>SkillMesh AI is a <strong>fully functional MVP</strong> with production-ready architecture:</p>
<ul>
<li>✅ <strong>117 passing tests</strong></li>
<li>✅ <strong>83-skill taxonomy</strong> with prerequisites and relationships</li>
<li>✅ <strong>GitHub analyzer</strong> with 0-100 proficiency scoring</li>
<li>✅ <strong>Deterministic scoring</strong> algorithm (explainable, not black-box)</li>
<li>✅ <strong>TutMesh</strong> progress tracker with automatic streaks</li>
<li>✅ <strong>PDF export</strong> with styled roadmaps</li>
<li>✅ <strong>Privacy-first</strong> architecture (resume in memory, history in the browser, optional server-backed features are opt-in)</li>
<li>✅ <strong>Works without API keys</strong> (heuristic fallback)</li>
</ul>

<h3>Live Metrics</h3>
<ul>
<li>Total analyses performed: [LIVE_DATA:total_analyses]</li>
<li>Active features: [LIVE_DATA:active_features]</li>
<li>Skill taxonomy size: [LIVE_DATA:skill_taxonomy_size]</li>
<li>Passing tests: [LIVE_DATA:test_count]</li>
</ul>""",
        "published": True,
    },
    {
        "title": "Competition",
        "slug": "competition",
        "category": "pitch",
        "icon": "⚔️",
        "order": 7,
        "summary": "How SkillMesh AI differs from existing solutions in the career and hiring space.",
        "content": """<h3>Competitive Landscape</h3>
<table>
<tr><th>Competitor</th><th>Approach</th><th>Limitation</th><th>SkillMesh Advantage</th></tr>
<tr><td>LinkedIn Skill Assessments</td><td>Multiple-choice quizzes</td><td>No real-world evidence, no learning path</td><td>GitHub code analysis, personalized roadmap</td></tr>
<tr><td>HackerRank/LeetCode</td><td>Coding challenges</td><td>Narrow focus, no career guidance</td><td>Full-stack analysis, career development</td></tr>
<tr><td>Coursera/edX</td><td>Course platforms</td><td>No job-specific gap analysis</td><td>Job-targeted learning, prerequisite ordering</td></tr>
<tr><td>Resume parsers (Workday)</td><td>Keyword matching</td><td>Black-box, no transparency</td><td>Explainable scoring, cross-check validation</td></tr>
<tr><td>Career coaches</td><td>Human guidance</td><td>Expensive, not scalable</td><td>AI-powered, free, instant</td></tr>
</table>""",
        "published": True,
    },
    {
        "title": "Unique Advantage",
        "slug": "unique-advantage",
        "category": "pitch",
        "icon": "🏆",
        "order": 8,
        "summary": "Six core differentiators that make SkillMesh AI fundamentally different from existing tools.",
        "content": """<h3>What Makes Us Different</h3>
<ol>
<li><strong>Privacy-First:</strong> Resume processed in memory, analysis history in the browser, no tracking. Optional waitlist, proof links, screening and recruiter accounts store only what you submit.</li>
<li><strong>Explainable AI:</strong> Every score can be traced to specific evidence. Deterministic formula, not black-box ML.</li>
<li><strong>Works Without API Keys:</strong> Full functionality via rule-based heuristic fallback. AI is an enhancement, not a dependency.</li>
<li><strong>GitHub Cross-Check:</strong> Validates resume claims with public code evidence. Flags confirmed skills, resume-only claims, and GitHub-only skills.</li>
<li><strong>Curated Resources:</strong> Quality-scored, vetted free resources. No affiliate links, no invented URLs.</li>
<li><strong>Prerequisite-Ordered Roadmaps:</strong> Topological sort ensures you learn foundations before advanced topics.</li>
</ol>""",
        "published": True,
    },
    {
        "title": "Go-To-Market",
        "slug": "go-to-market",
        "category": "pitch",
        "icon": "🎯",
        "order": 9,
        "summary": "Three-phase strategy from developer community to enterprise adoption.",
        "content": """<h3>Phase 1: Developer Community (Months 1-3)</h3>
<ul>
<li>Open-source GitHub analyzer component</li>
<li>Developer-focused content marketing (blog posts on skill gaps)</li>
<li>Reddit, Hacker News, Dev.to engagement</li>
<li>Free tier with no registration friction</li>
</ul>

<h3>Phase 2: Career Changers & Students (Months 4-6)</h3>
<ul>
<li>University partnerships (career centers)</li>
<li>Bootcamp integrations</li>
<li>YouTube content on career transitions</li>
</ul>

<h3>Phase 3: Enterprise & Recruiters (Months 7-12)</h3>
<ul>
<li>Recruiter dashboard for candidate readiness</li>
<li>API for ATS integrations (Workday, Greenhouse, Lever)</li>
<li>White-label option for career platforms</li>
</ul>""",
        "published": True,
    },
    {
        "title": "Vision",
        "slug": "vision",
        "category": "pitch",
        "icon": "🔭",
        "order": 10,
        "summary": "The long-term vision for SkillMesh AI as the global standard for career intelligence.",
        "content": """<h3>Our Vision</h3>
<blockquote>To become the global standard for career intelligence — where every job seeker understands their readiness, knows exactly what to learn, and has a clear path to their career goals, while employers connect with genuinely qualified candidates.</blockquote>

<h3>Long-Term Goals</h3>
<ul>
<li><strong>Expand beyond tech roles:</strong> Design, marketing, finance, healthcare</li>
<li><strong>Multi-language support:</strong> Reach global job markets</li>
<li><strong>On-device AI:</strong> Complete privacy with local LLM processing</li>
<li><strong>Platform integrations:</strong> LinkedIn, Indeed, Glassdoor</li>
<li><strong>Skill verification badges:</strong> Employer-recognized credentials</li>
</ul>""",
        "published": True,
    },

    # Technical Documentation sections
    {
        "title": "Product Overview",
        "slug": "product-overview",
        "category": "technical",
        "icon": "📦",
        "order": 20,
        "summary": "What SkillMesh AI does, who it's for, and core use cases.",
        "content": """<h3>What It Does</h3>
<p>SkillMesh AI analyzes a candidate's complete professional profile (resume, GitHub, skills) against a target job description to generate:</p>
<ol>
<li><strong>Compatibility Score</strong> (0-100) with explainable breakdown across 5 dimensions</li>
<li><strong>Skill Gap Analysis</strong> showing what's missing and why it matters</li>
<li><strong>Personalized Learning Roadmap</strong> with curated free resources, ordered by prerequisites</li>
<li><strong>Progress Tracking</strong> via TutMesh (in-browser tracker with automatic streaks)</li>
</ol>

<h3>Resource Discovery</h3>
<p>Free learning resources are link-checked and quality-scored. When a site blocks framing, a server-side reader view extracts the article into plain text—used for sites such as MDN, javascript.info and Docker docs.</p>

<h3>Target Users</h3>
<ul>
<li>Job seekers (developers, engineers, tech professionals)</li>
<li>Career changers transitioning into tech</li>
<li>Students preparing for internships/junior roles</li>
<li>Self-taught developers building portfolios</li>
</ul>

<h3>Core Use Cases</h3>
<ol>
<li><strong>Pre-application readiness check:</strong> "Am I qualified for this job?"</li>
<li><strong>Skill gap identification:</strong> "What am I missing?"</li>
<li><strong>Learning path generation:</strong> "What should I learn, in what order?"</li>
<li><strong>Progress tracking:</strong> "Am I making progress toward my goal?"</li>
<li><strong>Resume validation:</strong> "Does my GitHub back up my resume claims?"</li>
</ol>""",
        "published": True,
    },
    {
        "title": "Architecture",
        "slug": "architecture",
        "category": "technical",
        "icon": "🏗️",
        "order": 21,
        "summary": "System architecture from UI through API, services, AI, and data layers.",
        "content": """<h3>Application Structure</h3>
<table>
<tr><th>App</th><th>Responsibility</th></tr>
<tr><td><code>skillmesh/</code></td><td>Django settings, root URL configuration</td></tr>
<tr><td><code>taxonomy/</code></td><td>Skill model (83+ skills), seed data, alias normalizer</td></tr>
<tr><td><code>resources/</code></td><td>LearningResource + Channel models, quality scoring, discovery</td></tr>
<tr><td><code>analyzer/</code></td><td>Core pipeline: parsing, extraction, scoring, roadmap, GitHub</td></tr>
<tr><td><code>web/</code></td><td>Dashboard templates, JavaScript, CSS, privacy middleware</td></tr>
<tr><td><code>docs/</code></td><td>This documentation module with access control</td></tr>
</table>

<h3>Request Flow</h3>
<ol>
<li><strong>UI Layer:</strong> Vanilla JS handles file upload, form input, and result display</li>
<li><strong>API Layer:</strong> Django REST endpoints with rate limiting and CSP headers</li>
<li><strong>Service Layer:</strong> Extraction, scoring, roadmap generation, GitHub analysis</li>
<li><strong>AI Layer:</strong> Claude (optional) with heuristic fallback, skill normalization</li>
<li><strong>Data Layer:</strong> SQLite for taxonomy and resources, localStorage for user data</li>
</ol>

<h3>Knowledge Graph</h3>
<p>Codebase analysis reveals <strong>785 nodes</strong>, <strong>1,742 edges</strong>, <strong>36 communities</strong>, and <strong>zero import cycles</strong> — indicating clean modular architecture.</p>""",
        "published": True,
    },
    {
        "title": "Technology Stack",
        "slug": "technology-stack",
        "category": "technical",
        "icon": "🛠️",
        "order": 22,
        "summary": "Complete technology stack from frontend to backend, AI, and infrastructure.",
        "content": """<h3>Full Stack</h3>
<table>
<tr><th>Layer</th><th>Technology</th><th>Purpose</th></tr>
<tr><td>Frontend</td><td>Vanilla JavaScript (ES6+)</td><td>UI logic, no build step, no frameworks</td></tr>
<tr><td>Frontend</td><td>CSS3 (Custom)</td><td>Light/dark themes, responsive, gradient design</td></tr>
<tr><td>Frontend</td><td>tesseract.js 5.1.1</td><td>In-browser OCR for job screenshots</td></tr>
<tr><td>Backend</td><td>Python 3.12+</td><td>Core application logic</td></tr>
<tr><td>Backend</td><td>Django 5</td><td>Web framework, ORM, admin, middleware</td></tr>
<tr><td>Backend</td><td>SQLite</td><td>Skill taxonomy, learning resource cache</td></tr>
<tr><td>AI</td><td>Claude Opus 5.5 (Anthropic, <code>claude-opus-5-5</code>)</td><td>Structured extraction (optional)</td></tr>
<tr><td>AI</td><td>Anthropic SDK</td><td>API client with structured outputs</td></tr>
<tr><td>PDF</td><td>ReportLab</td><td>Roadmap PDF generation</td></tr>
<tr><td>HTTP</td><td>requests</td><td>SSRF-safe fetching, GitHub API, YouTube API</td></tr>
<tr><td>Testing</td><td>Django test framework</td><td>117 unit tests</td></tr>
<tr><td>Testing</td><td>Playwright</td><td>End-to-end browser tests</td></tr>
</table>

<h3>Design Philosophy</h3>
<p>Minimal dependencies. Each library serves a clear purpose and is auditable. No build step, no framework overhead, full control over security headers and CSP compliance.</p>""",
        "published": True,
    },
    {
        "title": "API Documentation",
        "slug": "api-documentation",
        "category": "technical",
        "icon": "🔌",
        "order": 23,
        "summary": "Complete API reference for internal and external endpoints.",
        "live_data_source": "api_endpoints",
        "content": """<h3>APIs Exposed</h3>
<table>
<tr><th>Endpoint</th><th>Method</th><th>Auth</th><th>Purpose</th></tr>
<tr><td><code>/api/health/</code></td><td>GET</td><td>None</td><td>Feature availability status</td></tr>
<tr><td><code>/api/resume/parse/</code></td><td>POST</td><td>None</td><td>Resume file or text → profile</td></tr>
<tr><td><code>/api/job/scrape/</code></td><td>POST</td><td>None</td><td>Public URL → job text</td></tr>
<tr><td><code>/api/job/parse/</code></td><td>POST</td><td>None</td><td>Job text → skills, years, level</td></tr>
<tr><td><code>/api/github/analyze/</code></td><td>POST</td><td>None</td><td>GitHub username → skills with levels</td></tr>
<tr><td><code>/api/analyze/</code></td><td>POST</td><td>None</td><td>Full analysis: score report + roadmap</td></tr>
<tr><td><code>/api/roadmap/pdf/</code></td><td>POST</td><td>None</td><td>Roadmap → styled PDF</td></tr>
<tr><td><code>/docs/</code></td><td>GET</td><td>Visibility config</td><td>Documentation page</td></tr>
<tr><td><code>/docs/admin/</code></td><td>GET</td><td>Staff required</td><td>Admin panel</td></tr>
</table>

<h3>APIs Used (External)</h3>
<table>
<tr><th>API</th><th>Provider</th><th>Purpose</th><th>Auth</th></tr>
<tr><td>Claude API</td><td>Anthropic</td><td>Resume/job extraction</td><td>API Key</td></tr>
<tr><td>GitHub API</td><td>GitHub</td><td>Public repo analysis</td><td>OAuth/Token</td></tr>
<tr><td>YouTube Data API</td><td>Google</td><td>Video discovery (optional)</td><td>API Key</td></tr>
<tr><td>Brave Search API</td><td>Brave</td><td>Article discovery (optional)</td><td>API Key</td></tr>
<tr><td>YouTube oEmbed</td><td>YouTube</td><td>Video verification</td><td>None (keyless)</td></tr>
</table>

<h3>Auth Model</h3>
<ul>
<li><strong>Public endpoints:</strong> No authentication required, rate-limited per IP</li>
<li><strong>Admin endpoints:</strong> Django staff login (<code>@staff_member_required</code>)</li>
<li><strong>GitHub OAuth:</strong> Optional, stored in HttpOnly session cookie, no scopes</li>
</ul>""",
        "published": True,
    },
    {
        "title": "Security & Privacy",
        "slug": "security-privacy",
        "category": "technical",
        "icon": "🔒",
        "order": 24,
        "summary": "Comprehensive security measures and privacy-first data handling.",
        "content": """<h3>Privacy Model</h3>
<table>
<tr><th>Data</th><th>Location</th><th>Retention</th></tr>
<tr><td>Resume file/text</td><td>Request memory only</td><td>Session only</td></tr>
<tr><td>Job URL content</td><td>Fetched once, then discarded</td><td>Session only</td></tr>
<tr><td>Job screenshots</td><td>OCR in browser (tesseract.js)</td><td>Never leaves device</td></tr>
<tr><td>Text sent to LLM</td><td>PII redacted first</td><td>Not stored</td></tr>
<tr><td>Saved analyses</td><td>Browser localStorage</td><td>User-controlled</td></tr>
<tr><td>SQLite database</td><td>Public data only</td><td>Permanent (taxonomy, resources)</td></tr>
</table>

<h3>Security Measures</h3>
<ul>
<li><strong>PII redaction:</strong> Emails, phones, addresses stripped before LLM processing</li>
<li><strong>SSRF-safe fetching:</strong> URL validation, private IP blocking, redirect re-verification</li>
<li><strong>Content Security Policy:</strong> Strict CSP, no inline scripts, no eval</li>
<li><strong>Rate limiting:</strong> Per-IP limits on all API endpoints</li>
<li><strong>Memory-only processing:</strong> Resume files never written to disk</li>
<li><strong>HttpOnly cookies:</strong> GitHub tokens not accessible to JavaScript</li>
<li><strong>Cache-Control: no-store:</strong> All API responses prevent caching</li>
<li><strong>Login-wall detection:</strong> Returns 422 for authenticated pages</li>
<li><strong>Prompt injection hardening:</strong> System prompt defenses against malicious content</li>
</ul>""",
        "published": True,
    },
    {
        "title": "Product Roadmap",
        "slug": "product-roadmap",
        "category": "technical",
        "icon": "🗺️",
        "order": 25,
        "summary": "Short, mid, and long-term development plans.",
        "content": """<h3>Shipped (v1.2.0 — December 2026)</h3>
<ul>
<li>Multi-job comparison dashboard (up to 10 postings side by side)</li>
<li>Server-graded skill verification quizzes (/quiz/)</li>
<li>Proof-link passport (/passport/) and opt-in candidate screening (/screening/)</li>
<li>Pilot waitlist and invite-only recruiter accounts</li>
</ul>

<h3>Short-term (Q1 2027)</h3>
<ul>
<li>Resume improvement suggestions (AI-powered)</li>
<li>Background job queue for live resource discovery</li>
<li>Production deployment guide</li>
</ul>

<h3>Mid-term (Q2-Q3 2027)</h3>
<ul>
<li>Optional cloud sync for TutMesh (opt-in account)</li>
<li>Recruiter dashboard for candidate readiness reports</li>
<li>API for ATS integrations (Workday, Greenhouse, Lever)</li>
<li>Skill verification badges (employer-recognized)</li>
<li>Multi-language support (i18n)</li>
</ul>

<h3>Long-term (2028+)</h3>
<ul>
<li>On-device AI for complete privacy (local LLM)</li>
<li>Non-tech role expansion (design, marketing, finance)</li>
<li>Integration with major job platforms (LinkedIn, Indeed)</li>
<li>White-label option for career platforms</li>
<li>Skill gap analytics for universities/bootcamps</li>
</ul>""",
        "published": True,
    },
    {
        "title": "Changelog",
        "slug": "changelog",
        "category": "technical",
        "icon": "📝",
        "order": 26,
        "summary": "Version history and release notes.",
        "content": """<h3>v1.2.0 — December 2026</h3>
<ul>
<li>✅ Multi-job comparison dashboard (up to 10 postings)</li>
<li>✅ Skill verification quizzes with server-side grading (/quiz/)</li>
<li>✅ Public proof-link passport (/passport/)</li>
<li>✅ Opt-in candidate screening board (/screening/)</li>
<li>✅ Pilot waitlist and invite-only recruiter login (/verification/, /recruiter/login/)</li>
<li>✅ Mixed-paragraph job extraction keeps required skills required</li>
<li>✅ 117 passing tests</li>
</ul>

<h3>v1.1.0 — November 2026</h3>
<ul>
<li>✅ GitHub repository analyzer with 0-100 proficiency scoring</li>
<li>✅ GitHub OAuth sign-in with free analysis allowance</li>
<li>✅ TutMesh progress tracker with automatic streaks</li>
<li>✅ PDF export with styled roadmap</li>
<li>✅ Difficulty filter (Easy/Medium/Hard)</li>
<li>✅ History panel with de-duplication</li>
<li>✅ Light/dark theme support</li>
<li>✅ In-app video player and content preview</li>
<li>✅ Course syllabus mining from Coursera</li>
<li>✅ 71 passing tests (63 analyzer, 8 resources)</li>
<li>✅ /docs module with access control and scheduling</li>
</ul>

<h3>v1.0.0 — November 2026</h3>
<ul>
<li>✅ Resume parsing (PDF/DOCX/TXT)</li>
<li>✅ Job URL scraping (JSON-LD, main-content fallback)</li>
<li>✅ Job screenshot OCR (browser-based)</li>
<li>✅ Deterministic scoring algorithm</li>
<li>✅ Learning roadmap generation</li>
<li>✅ Skill taxonomy (83 skills with aliases)</li>
<li>✅ Resource quality scoring</li>
<li>✅ Privacy-first architecture</li>
<li>✅ SSRF-safe fetching</li>
<li>✅ 34 passing tests</li>
</ul>""",
        "published": True,
    },
]


class Command(BaseCommand):
    help = "Seed default documentation sections, visibility config, and team members."

    def handle(self, *args, **options):
        # Create visibility config with default schedule
        config, created = DocsVisibilityConfig.objects.get_or_create(
            pk=1,
            defaults={
                "is_public": True,
                "start_datetime": None,
                "end_datetime": None,
                "override_enabled": True,
            },
        )
        if created:
            self.stdout.write(self.style.SUCCESS("Created default visibility config (override enabled)."))
        else:
            self.stdout.write("Visibility config already exists.")

        # Create default team members
        team_data = [
            {
                "full_name": "Hadiul Alam Hredoy",
                "role": "Full Stack Developer & Team Lead",
                "email": "",
                "order": 0,
                "active": True,
            },
            {
                "full_name": "MD Sirajul Islam",
                "role": "Full Stack Developer",
                "email": "",
                "order": 1,
                "active": True,
            },
            {
                "full_name": "Rishad Imtinan",
                "role": "Marketing Lead",
                "email": "",
                "order": 2,
                "active": True,
            },
            {
                "full_name": "Sultan Mahmud Prince",
                "role": "Founder & Advisor",
                "email": "",
                "order": 3,
                "active": True,
            },
            {
                "full_name": "Mahina Hoque",
                "role": "Front-End Developer",
                "email": "",
                "order": 4,
                "active": True,
            },
            {
                "full_name": "Abdur Rahim",
                "role": "Product Lead",
                "email": "",
                "order": 5,
                "active": True,
            },
        ]

        for member_data in team_data:
            member, created = TeamMember.objects.get_or_create(
                full_name=member_data["full_name"],
                defaults={
                    "role": member_data["role"],
                    "email": member_data["email"],
                    "order": member_data["order"],
                    "active": member_data["active"],
                },
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Created team member: {member_data['full_name']}"))
            else:
                self.stdout.write(f"Team member '{member_data['full_name']}' already exists.")

        # Create documentation sections
        created_count = 0
        updated_count = 0
        for data in DEFAULT_SECTIONS:
            section, created = DocsSection.objects.update_or_create(
                slug=data["slug"],
                defaults={
                    "title": data["title"],
                    "category": data["category"],
                    "icon": data.get("icon", ""),
                    "order": data["order"],
                    "summary": data.get("summary", ""),
                    "content": data["content"],
                    "published": data.get("published", True),
                    "live_data_source": data.get("live_data_source", ""),
                },
            )
            if created:
                created_count += 1
            else:
                updated_count += 1

        self.stdout.write(self.style.SUCCESS(
            f"Seeded {created_count} new sections, updated {updated_count} existing sections."
        ))
        self.stdout.write(self.style.SUCCESS(f"Total: {DocsSection.objects.count()} sections."))
