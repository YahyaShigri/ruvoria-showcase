(function () {
  "use strict";
  var body = document.body;
  var toggle = document.querySelector(".hamburger");
  var drawer = document.getElementById("drawer");
  var shade = document.querySelector(".shade");
  var closeBtn = document.querySelector(".drawer-close");
  if (!toggle || !drawer || !shade) return;

  var desktop = window.matchMedia("(min-width: 864px)");

  function setOpen(open) {
    drawer.classList.toggle("is-open", open);
    shade.classList.toggle("is-open", open);
    body.classList.toggle("menu-open", open);
    toggle.setAttribute("aria-expanded", open ? "true" : "false");
    toggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    if (open) {
      shade.hidden = false;
      var first = drawer.querySelector("a, button");
      if (first) first.focus();
    } else if (!desktop.matches) {
      toggle.focus({ preventScroll: true });
    }
  }

  toggle.addEventListener("click", function () {
    setOpen(!drawer.classList.contains("is-open"));
  });
  shade.addEventListener("click", function () { setOpen(false); });
  if (closeBtn) closeBtn.addEventListener("click", function () { setOpen(false); });
  drawer.addEventListener("click", function (e) {
    if (e.target.closest("a")) setOpen(false);
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && drawer.classList.contains("is-open")) setOpen(false);
  });
  desktop.addEventListener("change", function (e) {
    if (e.matches) setOpen(false);
  });

  // Mark the current section link while scrolling.
  var links = Array.prototype.slice.call(drawer.querySelectorAll('a.nav-link[href^="#"]'));
  if ("IntersectionObserver" in window && links.length) {
    var map = {};
    links.forEach(function (a) { map[a.getAttribute("href").slice(1)] = a; });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting && map[en.target.id]) {
          links.forEach(function (a) { a.removeAttribute("aria-current"); });
          map[en.target.id].setAttribute("aria-current", "true");
        }
      });
    }, { rootMargin: "-45% 0px -50% 0px" });
    Object.keys(map).forEach(function (id) {
      var el = document.getElementById(id);
      if (el) io.observe(el);
    });
    // At the top of the page no section is current.
    window.addEventListener("scroll", function () {
      if (window.scrollY < 120) {
        links.forEach(function (a) { a.removeAttribute("aria-current"); });
      }
    }, { passive: true });
  }

  // Gentle scroll reveal. Skipped when the visitor prefers reduced motion.
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var targets = document.querySelectorAll(".section-head, .category-head, .card, .steps li, .info-card, .tile, .faq details, .social li, .glance, .two-col > div, .notice, .cta > *, .table-wrap, .chips, .footer-grid > div, .stat");
  if ("IntersectionObserver" in window && !reduce) {
    var ro = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var el = en.target;
        el.classList.add("in");
        ro.unobserve(el);
        el.addEventListener("transitionend", function done(ev) {
          if (ev.target !== el || ev.propertyName !== "opacity") return;
          el.classList.remove("reveal", "in");
          el.style.removeProperty("--rd");
          el.removeEventListener("transitionend", done);
        });
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.12 });
    Array.prototype.forEach.call(targets, function (el, i) {
      var sib = Array.prototype.indexOf.call(el.parentNode.children, el);
      el.style.setProperty("--rd", ((sib % 4) * 0.07).toFixed(2) + "s");
      el.classList.add("reveal");
      ro.observe(el);
    });
  }

  // Owner preview panel for pending choices. Only shown with ?preview=1.
  if (/[?&]preview=1/.test(window.location.search)) {
    var root = document.documentElement;
    var panel = document.createElement("div");
    panel.className = "preview-panel";
    panel.innerHTML =
      "<strong>Preview options (pending choices)</strong>" +
      '<fieldset><legend>Background and text</legend>' +
      '<label><input type="radio" name="theme" value="a" checked> Option A: white #FFFFFF, charcoal #2B2B2B</label>' +
      '<label><input type="radio" name="theme" value="b"> Option B: off-white #FBF6F4, charcoal #1A1A1A</label></fieldset>' +
      '<fieldset><legend>Buy on Etsy button</legend>' +
      '<label><input type="radio" name="btn" value="a" checked> Option A: maroon outline</label>' +
      '<label><input type="radio" name="btn" value="b"> Option B: pink background, maroon text</label></fieldset>';
    panel.addEventListener("change", function (e) {
      var t = e.target;
      if (t.name === "theme") root.setAttribute("data-theme", t.value);
      if (t.name === "btn") root.setAttribute("data-btn", t.value);
    });
    document.body.appendChild(panel);
  }
})();

// Product gallery: clicking a thumbnail swaps the main image.
(function () {
  "use strict";
  var gal = document.querySelector("[data-gallery]");
  if (!gal) return;
  var main = gal.querySelector("[data-gallery-main]");
  var thumbs = Array.prototype.slice.call(gal.querySelectorAll(".gthumb"));
  thumbs.forEach(function (t) {
    t.addEventListener("click", function () {
      main.src = t.getAttribute("data-full");
      main.alt = t.getAttribute("data-alt");
      main.width = +t.getAttribute("data-w");
      main.height = +t.getAttribute("data-h");
      thumbs.forEach(function (o) { o.removeAttribute("aria-current"); });
      t.setAttribute("aria-current", "true");
    });
  });
})();
