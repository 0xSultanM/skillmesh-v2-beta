/**
 * SkillMesh AI — Documentation JavaScript
 * Handles: search, navigation highlighting, export, live data polling, back-to-top, theme toggle
 */
(function () {
    'use strict';

    // ---- Theme Toggle ----
    var THEME_KEY = 'skillmesh_docs_theme';
    var themeToggle = document.getElementById('docsThemeToggle');
    var themeIcon = document.getElementById('themeIcon');
    var html = document.documentElement;

    function getPreferredTheme() {
        var saved = localStorage.getItem(THEME_KEY);
        if (saved) return saved;
        return window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
    }

    function applyTheme(theme) {
        html.setAttribute('data-theme', theme);
        if (themeIcon) {
            themeIcon.textContent = theme === 'dark' ? '☀️' : '🌙';
        }
        if (themeToggle) {
            themeToggle.setAttribute('aria-label', 'Switch to ' + (theme === 'dark' ? 'light' : 'dark') + ' mode');
        }
    }

    // Apply theme on load
    applyTheme(getPreferredTheme());

    // Theme toggle click handler
    if (themeToggle) {
        themeToggle.addEventListener('click', function () {
            var current = html.getAttribute('data-theme') || 'light';
            var next = current === 'dark' ? 'light' : 'dark';
            localStorage.setItem(THEME_KEY, next);
            applyTheme(next);
        });
    }

    // Listen for system theme changes
    if (window.matchMedia) {
        window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', function (e) {
            if (!localStorage.getItem(THEME_KEY)) {
                applyTheme(e.matches ? 'dark' : 'light');
            }
        });
    }

    // ---- Back to Top ----
    var backTop = document.getElementById('docsBackTop');
    if (backTop) {
        window.addEventListener('scroll', function () {
            if (window.scrollY > 400) {
                backTop.classList.add('visible');
            } else {
                backTop.classList.remove('visible');
            }
        });
        backTop.addEventListener('click', function () {
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }

    // ---- TOC Active Link Highlighting ----
    var tocLinks = document.querySelectorAll('.docs-toc-link');
    var sections = document.querySelectorAll('.docs-section, .docs-section-group');

    function updateActiveToc() {
        var scrollPos = window.scrollY + 120;
        var current = '';
        sections.forEach(function (section) {
            if (section.offsetTop <= scrollPos) {
                current = section.id;
            }
        });
        tocLinks.forEach(function (link) {
            link.classList.remove('active');
            if (link.getAttribute('href') === '#' + current) {
                link.classList.add('active');
            }
        });
    }

    if (tocLinks.length > 0) {
        window.addEventListener('scroll', updateActiveToc);
        updateActiveToc();
    }

    // ---- Smooth Scroll for TOC Links ----
    tocLinks.forEach(function (link) {
        link.addEventListener('click', function (e) {
            var href = this.getAttribute('href');
            if (href && href.startsWith('#')) {
                e.preventDefault();
                var target = document.querySelector(href);
                if (target) {
                    target.scrollIntoView({ behavior: 'smooth', block: 'start' });
                }
            }
        });
    });

    // ---- Global Search ----
    var searchInput = document.getElementById('docsSearch');
    var searchResults = document.getElementById('docsSearchResults');
    var allSections = [];

    if (searchInput && searchResults) {
        // Build search index from DOM
        document.querySelectorAll('.docs-section').forEach(function (section) {
            var title = section.querySelector('.docs-section-title');
            var content = section.querySelector('.docs-section-content');
            if (title && content) {
                var summary = section.querySelector('.docs-section-summary');
                allSections.push({
                    id: section.id,
                    title: title.textContent.trim(),
                    text: content.textContent.trim() + (summary ? ' ' + summary.textContent.trim() : ''),
                });
            }
        });

        searchInput.addEventListener('input', function () {
            var query = this.value.trim().toLowerCase();
            if (query.length < 2) {
                searchResults.classList.remove('active');
                return;
            }

            var matches = allSections.filter(function (s) {
                return s.title.toLowerCase().indexOf(query) !== -1 ||
                       s.text.toLowerCase().indexOf(query) !== -1;
            });

            if (matches.length === 0) {
                searchResults.innerHTML = '<div class="docs-search-result-item">No results found</div>';
            } else {
                searchResults.innerHTML = matches.map(function (s) {
                    return '<div class="docs-search-result-item" data-target="' + s.id + '">' +
                           '<strong>' + escapeHtml(s.title) + '</strong>' +
                           '</div>';
                }).join('');
            }

            searchResults.classList.add('active');

            // Click handlers for results
            searchResults.querySelectorAll('.docs-search-result-item[data-target]').forEach(function (item) {
                item.addEventListener('click', function () {
                    var target = document.getElementById(this.dataset.target);
                    if (target) {
                        target.scrollIntoView({ behavior: 'smooth', block: 'start' });
                    }
                    searchResults.classList.remove('active');
                    searchInput.value = '';
                });
            });
        });

        // Close search on outside click
        document.addEventListener('click', function (e) {
            if (!searchInput.contains(e.target) && !searchResults.contains(e.target)) {
                searchResults.classList.remove('active');
            }
        });
    }

    // ---- Export Modal ----
    var exportBtn = document.getElementById('docsExportBtn');
    var exportModal = document.getElementById('docsExportModal');
    var modalClose = document.getElementById('docsModalClose');

    if (exportBtn && exportModal) {
        exportBtn.addEventListener('click', function () {
            exportModal.classList.add('active');
        });

        if (modalClose) {
            modalClose.addEventListener('click', function () {
                exportModal.classList.remove('active');
            });
        }

        exportModal.addEventListener('click', function (e) {
            if (e.target === exportModal) {
                exportModal.classList.remove('active');
            }
        });
    }

    // ---- Export PDF (print-based) ----
    var exportPdfBtn = document.getElementById('exportPdf');
    if (exportPdfBtn) {
        exportPdfBtn.addEventListener('click', function () {
            if (exportModal) exportModal.classList.remove('active');
            window.print();
        });
    }

    // ---- Export Markdown ----
    var exportMdBtn = document.getElementById('exportMd');
    if (exportMdBtn) {
        exportMdBtn.addEventListener('click', function () {
            if (exportModal) exportModal.classList.remove('active');
            var md = '# SkillMesh AI — Documentation\n\n';
            document.querySelectorAll('.docs-section').forEach(function (section) {
                var title = section.querySelector('.docs-section-title');
                var content = section.querySelector('.docs-section-content');
                if (title) {
                    md += '## ' + title.textContent.trim() + '\n\n';
                }
                if (content) {
                    md += content.innerText.trim() + '\n\n---\n\n';
                }
            });
            var blob = new Blob([md], { type: 'text/markdown' });
            var url = URL.createObjectURL(blob);
            var a = document.createElement('a');
            a.href = url;
            a.download = 'skillmesh-docs.md';
            a.click();
            URL.revokeObjectURL(url);
        });
    }

    // ---- Copy Shareable Link ----
    var copyLinkBtn = document.getElementById('copyLink');
    if (copyLinkBtn) {
        copyLinkBtn.addEventListener('click', function () {
            if (exportModal) exportModal.classList.remove('active');
            var url = window.location.href;
            if (navigator.clipboard) {
                navigator.clipboard.writeText(url).then(function () {
                    copyLinkBtn.textContent = 'Copied!';
                    setTimeout(function () { copyLinkBtn.textContent = 'Copy Shareable Link'; }, 2000);
                });
            } else {
                // Fallback
                var input = document.createElement('input');
                input.value = url;
                document.body.appendChild(input);
                input.select();
                document.execCommand('copy');
                document.body.removeChild(input);
                copyLinkBtn.textContent = 'Copied!';
                setTimeout(function () { copyLinkBtn.textContent = 'Copy Shareable Link'; }, 2000);
            }
        });
    }

    // ---- Live Data Polling ----
    function pollLiveData() {
        fetch('/docs/api/visibility/')
            .then(function (r) { return r.json(); })
            .then(function (data) {
                // Update any live indicators on the page
                var indicators = document.querySelectorAll('.docs-live-indicator');
                indicators.forEach(function (el) {
                    el.textContent = data.status === 'active' ? 'Live' : data.status;
                });
            })
            .catch(function () { /* silent */ });
    }

    // Poll every 60 seconds
    setInterval(pollLiveData, 60000);

    // ---- Real-time Stats Module ----
    function pollLiveStats() {
        fetch('/docs/api/stats/')
            .then(function (r) { return r.json(); })
            .then(function (data) {
                // Update stats elements if they exist
                var elements = {
                    'totalVisits': data.total_visits,
                    'totalAnalyses': data.total_analyses,
                    'activeUsers': data.active_users,
                    'resourcesCached': data.resources_cached,
                    'skillsInTaxonomy': data.skills_in_taxonomy,
                    'passingTests': data.passing_tests,
                };
                for (var id in elements) {
                    var el = document.getElementById(id);
                    if (el && elements[id] !== undefined) {
                        el.textContent = elements[id];
                    }
                }
            })
            .catch(function () { /* silent */ });
    }

    // Poll stats every 30 seconds
    pollLiveStats();
    setInterval(pollLiveStats, 30000);

    // ---- Mobile Nav Toggle ----
    var navToggle = document.getElementById('docsNavToggle');
    var navLinks = document.querySelector('.docs-nav-links');
    if (navToggle && navLinks) {
        navToggle.addEventListener('click', function () {
            navLinks.style.display = navLinks.style.display === 'flex' ? 'none' : 'flex';
            navLinks.style.flexDirection = 'column';
            navLinks.style.position = 'absolute';
            navLinks.style.top = '64px';
            navLinks.style.right = '24px';
            navLinks.style.background = 'var(--sm-bg-card)';
            navLinks.style.border = '1px solid var(--sm-border)';
            navLinks.style.borderRadius = 'var(--sm-radius)';
            navLinks.style.padding = '12px';
            navLinks.style.zIndex = '100';
        });
    }

    // ---- Utility ----
    function escapeHtml(str) {
        var div = document.createElement('div');
        div.appendChild(document.createTextNode(str));
        return div.innerHTML;
    }

})();
