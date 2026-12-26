document.addEventListener("DOMContentLoaded", () => {
  // Cinematic splash screen (smoothly plays on homepage load, respects reduced motion)
  const intro = document.getElementById("introOverlay");
  const skipBtn = document.getElementById("introSkipBtn");
  const prefersReduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (intro) {
    if (prefersReduced) {
      intro.classList.add("is-hidden");
    } else {
      const hideIntro = () => {
        intro.classList.add("is-hidden");
      };
      const timer = setTimeout(hideIntro, 2400);
      if (skipBtn) {
        skipBtn.addEventListener("click", () => {
          clearTimeout(timer);
          hideIntro();
        });
      }
    }
  }

  // Sticky navbar scroll state
  const navbar = document.getElementById("mainNavbar");
  if (navbar && !navbar.classList.contains("is-solid")) {
    const onScroll = () => navbar.classList.toggle("is-scrolled", window.scrollY > 36);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  // Mobile hamburger drawer
  const hamburger = document.getElementById("hamburgerBtn");
  const drawer = document.getElementById("mobileDrawer");
  const backdrop = document.getElementById("mobileBackdrop");
  const closeDrawer = () => {
    hamburger && hamburger.classList.remove("is-open");
    drawer && drawer.classList.remove("is-open");
    backdrop && backdrop.classList.remove("is-open");
    document.body.style.overflow = "";
  };
  if (hamburger && drawer) {
    hamburger.addEventListener("click", () => {
      const open = !drawer.classList.contains("is-open");
      hamburger.classList.toggle("is-open", open);
      drawer.classList.toggle("is-open", open);
      backdrop && backdrop.classList.toggle("is-open", open);
      document.body.style.overflow = open ? "hidden" : "";
    });
    backdrop && backdrop.addEventListener("click", closeDrawer);
    const closeBtn = document.getElementById("mobileCloseBtn");
    closeBtn && closeBtn.addEventListener("click", closeDrawer);
  }

  // Scroll reveal animations
  const reveals = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && reveals.length) {
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            io.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12 }
    );
    reveals.forEach((el) => io.observe(el));
  } else {
    reveals.forEach((el) => el.classList.add("is-visible"));
  }
});
