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

// Product gallery: thumbnails, side arrows, swipe, and a full-screen lightbox with zoom.
(function () {
  "use strict";
  var gal = document.querySelector("[data-gallery]");
  if (!gal) return;
  var main = gal.querySelector("[data-gallery-main]");
  var media = main.parentNode;
  var strip = gal.querySelector(".gthumbs");
  var thumbs = Array.prototype.slice.call(gal.querySelectorAll(".gthumb"));
  var n = thumbs.length;
  var cur = 0;

  var I = {
    prev: '<path d="M15 5l-7 7 7 7"/>',
    next: '<path d="M9 5l7 7-7 7"/>',
    close: '<path d="M6 6l12 12M18 6L6 18"/>',
    plus: '<path d="M12 5v14M5 12h14"/>',
    minus: '<path d="M5 12h14"/>'
  };
  function icon(name) {
    return '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">' + I[name] + "</svg>";
  }
  function button(cls, label, name) {
    var b = document.createElement("button");
    b.type = "button";
    b.className = cls;
    b.setAttribute("aria-label", label);
    b.innerHTML = icon(name);
    return b;
  }
  function data(i) {
    var t = thumbs[i];
    return { src: t.getAttribute("data-full"), alt: t.getAttribute("data-alt"), w: +t.getAttribute("data-w"), h: +t.getAttribute("data-h") };
  }
  function wrap(i) { return (i + n) % n; }

  // ----- inline gallery -----
  var prevBtn = button("g-arrow g-prev", "Previous image", "prev");
  var nextBtn = button("g-arrow g-next", "Next image", "next");
  media.appendChild(prevBtn);
  media.appendChild(nextBtn);
  main.setAttribute("tabindex", "0");
  main.setAttribute("role", "button");
  main.setAttribute("aria-label", "Open image full screen");
  main.classList.add("g-zoomable");

  var lb = null, lbImg, lbCount, lbStage, zoomInBtn, zoomOutBtn, lastFocus = null;
  var scale = 1, tx = 0, ty = 0, STEPS = [1, 1.75, 2.75, 4];
  var moved = false;

  function show(i) {
    cur = wrap(i);
    var d = data(cur);
    main.src = d.src; main.alt = d.alt; main.width = d.w; main.height = d.h;
    thumbs.forEach(function (t, k) {
      if (k === cur) t.setAttribute("aria-current", "true"); else t.removeAttribute("aria-current");
    });
    var t = thumbs[cur];
    strip.scrollTo({ left: t.offsetLeft - (strip.clientWidth - t.offsetWidth) / 2, behavior: "smooth" });
    [wrap(cur + 1), wrap(cur - 1)].forEach(function (k) { new Image().src = data(k).src; });
    if (lb && !lb.hidden) lbShow();
  }
  thumbs.forEach(function (t, k) { t.addEventListener("click", function () { show(k); }); });
  prevBtn.addEventListener("click", function (e) { e.stopPropagation(); show(cur - 1); });
  nextBtn.addEventListener("click", function (e) { e.stopPropagation(); show(cur + 1); });

  // swipe left/right
  function swipe(el, onLeft, onRight) {
    var x0 = null, y0 = 0;
    el.addEventListener("touchstart", function (e) {
      if (e.touches.length !== 1) { x0 = null; return; }
      x0 = e.touches[0].clientX; y0 = e.touches[0].clientY;
    }, { passive: true });
    el.addEventListener("touchend", function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0;
      x0 = null;
      if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy) * 1.4) { if (dx < 0) onLeft(); else onRight(); }
    }, { passive: true });
  }
  swipe(media, function () { show(cur + 1); }, function () { show(cur - 1); });
  gal.addEventListener("keydown", function (e) {
    if (e.key === "ArrowLeft") show(cur - 1);
    else if (e.key === "ArrowRight") show(cur + 1);
  });

  // ----- lightbox -----
  // Layout: top bar (counter, zoom, close), then side arrows + stage. The image is
  // contained inside the stage, so controls never sit on top of it.
  function build() {
    lb = document.createElement("div");
    lb.className = "lb";
    lb.hidden = true;
    lb.setAttribute("role", "dialog");
    lb.setAttribute("aria-modal", "true");
    lb.setAttribute("aria-label", "Image viewer");
    lbStage = document.createElement("div");
    lbStage.className = "lb-stage";
    lbImg = document.createElement("img");
    lbImg.className = "lb-img";
    lbImg.draggable = false;
    lbStage.appendChild(lbImg);
    var bar = document.createElement("div");
    bar.className = "lb-bar";
    lbCount = document.createElement("span");
    lbCount.className = "lb-count";
    lbCount.setAttribute("aria-live", "polite");
    zoomOutBtn = button("lb-btn", "Zoom out", "minus");
    zoomInBtn = button("lb-btn", "Zoom in", "plus");
    var closeBtn = button("lb-btn lb-close", "Close image viewer", "close");
    bar.appendChild(lbCount);
    var tools = document.createElement("div");
    tools.className = "lb-tools";
    tools.appendChild(zoomOutBtn); tools.appendChild(zoomInBtn); tools.appendChild(closeBtn);
    bar.appendChild(tools);
    var p = button("lb-btn lb-arrow lb-prev", "Previous image", "prev");
    var nx = button("lb-btn lb-arrow lb-next", "Next image", "next");
    lb.appendChild(bar); lb.appendChild(p); lb.appendChild(lbStage); lb.appendChild(nx);
    document.body.appendChild(lb);

    closeBtn.addEventListener("click", close);
    p.addEventListener("click", function () { show(cur - 1); });
    nx.addEventListener("click", function () { show(cur + 1); });
    zoomInBtn.addEventListener("click", function () { step(1); });
    zoomOutBtn.addEventListener("click", function () { step(-1); });
    lbStage.addEventListener("click", function (e) { if (e.target === lbStage && !moved) close(); });

    // Wheel: pan when zoomed (scroll up/down/left/right); Ctrl+wheel or pinch-on-trackpad zooms.
    lbStage.addEventListener("wheel", function (e) {
      e.preventDefault();
      if (e.ctrlKey || e.metaKey) { setScale(scale * (e.deltaY < 0 ? 1.15 : 1 / 1.15)); return; }
      if (scale > 1) { tx -= e.deltaX; ty -= e.deltaY; apply(); }
    }, { passive: false });

    // Pointer drag pans when zoomed (mouse and touch). Two fingers pinch to zoom.
    var pts = {}, drag = null, pinch = null, lastTap = 0;
    function count() { return Object.keys(pts).length; }
    function dist() {
      var k = Object.keys(pts);
      return Math.hypot(pts[k[0]].x - pts[k[1]].x, pts[k[0]].y - pts[k[1]].y);
    }
    lbStage.addEventListener("pointerdown", function (e) {
      if (e.target.closest && e.target.closest("button")) return;
      pts[e.pointerId] = { x: e.clientX, y: e.clientY };
      lbStage.setPointerCapture(e.pointerId);
      moved = false;
      if (count() === 2) { pinch = { d: dist(), s: scale }; drag = null; }
      else if (scale > 1) { drag = { x: e.clientX, y: e.clientY, tx: tx, ty: ty }; lbImg.classList.add("is-drag"); }
    });
    lbStage.addEventListener("pointermove", function (e) {
      if (!pts[e.pointerId]) return;
      pts[e.pointerId] = { x: e.clientX, y: e.clientY };
      if (pinch && count() === 2) { moved = true; setScale(pinch.s * dist() / pinch.d); return; }
      if (!drag) return;
      if (Math.abs(e.clientX - drag.x) + Math.abs(e.clientY - drag.y) > 3) moved = true;
      tx = drag.tx + e.clientX - drag.x;
      ty = drag.ty + e.clientY - drag.y;
      apply();
    });
    function endPtr(e) {
      var wasTap = !moved && pts[e.pointerId] && count() === 1 && e.type === "pointerup";
      delete pts[e.pointerId];
      pinch = null;
      if (count() === 0) { drag = null; lbImg.classList.remove("is-drag"); }
      else if (count() === 1 && scale > 1) {
        var k = Object.keys(pts)[0];
        drag = { x: pts[k].x, y: pts[k].y, tx: tx, ty: ty };
      }
      if (wasTap && e.target === lbImg) {
        var now = Date.now();
        if (now - lastTap < 320) { setScale(scale > 1 ? 1 : 2.5); lastTap = 0; } else lastTap = now;
      }
      setTimeout(function () { moved = false; }, 0);
    }
    lbStage.addEventListener("pointerup", endPtr);
    lbStage.addEventListener("pointercancel", endPtr);
    lbStage.addEventListener("dblclick", function (e) { if (e.pointerType !== "touch") setScale(scale > 1 ? 1 : 2.5); });

    // Swipe left/right changes image only when not zoomed.
    swipe(lbStage, function () { if (scale === 1) show(cur + 1); }, function () { if (scale === 1) show(cur - 1); });

    lb.addEventListener("keydown", function (e) {
      var pan = 60;
      if (e.key === "Escape") { e.preventDefault(); close(); }
      else if (e.key === "ArrowLeft") { if (scale > 1) { tx += pan; apply(); } else show(cur - 1); }
      else if (e.key === "ArrowRight") { if (scale > 1) { tx -= pan; apply(); } else show(cur + 1); }
      else if (e.key === "ArrowUp" && scale > 1) { e.preventDefault(); ty += pan; apply(); }
      else if (e.key === "ArrowDown" && scale > 1) { e.preventDefault(); ty -= pan; apply(); }
      else if (e.key === "+" || e.key === "=") step(1);
      else if (e.key === "-") step(-1);
      else if (e.key === "Tab") {
        var f = Array.prototype.slice.call(lb.querySelectorAll("button:not(:disabled)"));
        var first = f[0], last = f[f.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    });
    window.addEventListener("resize", function () { if (!lb.hidden) apply(); });
  }
  // Keep every part of the zoomed image reachable: the image may move only as far as
  // its scaled size exceeds the stage (centred when it is smaller than the stage).
  function apply() {
    var w = lbImg.offsetWidth * scale, h = lbImg.offsetHeight * scale;
    var maxX = Math.max(0, (w - lbStage.clientWidth) / 2);
    var maxY = Math.max(0, (h - lbStage.clientHeight) / 2);
    tx = Math.min(maxX, Math.max(-maxX, tx));
    ty = Math.min(maxY, Math.max(-maxY, ty));
    lbImg.style.transform = "translate(" + tx + "px," + ty + "px) scale(" + scale + ")";
    lbImg.classList.toggle("is-zoomed", scale > 1);
    lbStage.classList.toggle("is-zoomed", scale > 1);
    zoomOutBtn.disabled = scale <= 1;
    zoomInBtn.disabled = scale >= STEPS[STEPS.length - 1];
  }
  function setScale(v) {
    scale = Math.min(STEPS[STEPS.length - 1], Math.max(1, v));
    if (scale === 1) { tx = 0; ty = 0; }
    apply();
  }
  function step(dir) {
    var k, next = scale;
    if (dir > 0) { for (k = 0; k < STEPS.length; k++) if (STEPS[k] > scale + 0.01) { next = STEPS[k]; break; } }
    else { for (k = STEPS.length - 1; k >= 0; k--) if (STEPS[k] < scale - 0.01) { next = STEPS[k]; break; } }
    setScale(next);
  }
  function lbShow() {
    var d = data(cur);
    lbImg.onload = apply;
    lbImg.src = d.src; lbImg.alt = d.alt;
    lbCount.textContent = (cur + 1) + " / " + n;
    scale = 1; tx = 0; ty = 0;
    apply();
  }
  function open() {
    if (!lb) build();
    lastFocus = document.activeElement;
    lb.hidden = false;
    document.documentElement.classList.add("lb-open");
    lbShow();
    lb.querySelector(".lb-close").focus();
  }
  function close() {
    lb.hidden = true;
    document.documentElement.classList.remove("lb-open");
    if (lastFocus && lastFocus.focus) lastFocus.focus({ preventScroll: true });
  }
  main.addEventListener("click", open);
  main.addEventListener("keydown", function (e) {
    if (e.key === "Enter" || e.key === " ") { e.preventDefault(); e.stopPropagation(); open(); }
  });
})();
