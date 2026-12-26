/* Mobile menu toggle functionality. Loaded on all pages. */
(() => {
  "use strict";
  
  function initMobileMenu() {
    var toggle = document.getElementById('mobileMenuToggle');
    var sidebar = document.getElementById('sidebar');
    if (!toggle || !sidebar) return;
    
    function setOpen(open) {
      sidebar.classList.toggle('open', open);
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    }

    toggle.setAttribute('aria-expanded', 'false');
    toggle.addEventListener('click', function() {
      setOpen(!sidebar.classList.contains('open'));
    });

    // Close sidebar when clicking outside on mobile
    document.addEventListener('click', function(e) {
      if (window.innerWidth <= 768 && !sidebar.contains(e.target) && e.target !== toggle) {
        setOpen(false);
      }
    });

    document.addEventListener('keydown', function(e) {
      if (e.key === 'Escape') setOpen(false);
    });

    // Crossing the breakpoint must never leave the off-canvas panel visible.
    window.addEventListener('resize', function() {
      if (window.innerWidth > 768) setOpen(false);
    });
  }
  
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initMobileMenu);
  } else {
    initMobileMenu();
  }
})();
