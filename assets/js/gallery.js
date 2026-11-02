/* gallery.js: album filter and full-screen photo viewer for /photos/. Ownership: gallery.
   Loaded only on the photos page (front matter `scripts:`), deferred, after main.js.

   Without this script the page still works: every album is shown, and each thumbnail is a
   link to its full-size JPEG. With it:
     - the album chips filter the page and keep the choice in the URL hash (/photos/#research);
     - thumbnails become buttons that open a modal <dialog> viewer with Previous/Next,
       a counter, the caption, keyboard control (Esc, arrow keys, Home/End), swipe, a focus
       trap, and focus returned to the thumbnail on close. Neighbouring photos are preloaded. */
(function () {
  "use strict";

  var root = document.querySelector("[data-gallery]");
  if (!root) return;

  var slice = Array.prototype.slice;
  function $all(sel, scope) {
    return slice.call((scope || document).querySelectorAll(sel));
  }

  /* ------------------------------------------------------------------ filter */
  var albums = $all("[data-album]", root);
  var chips = $all("[data-filter]", root);
  var filterBar = root.querySelector("[data-gallery-filters]");
  var status = root.querySelector("[data-gallery-status]");
  var slugs = albums.map(function (a) { return a.getAttribute("data-album"); });
  var total = albums.reduce(function (sum, a) {
    return sum + (parseInt(a.getAttribute("data-count"), 10) || 0);
  }, 0);

  function titleOf(slug) {
    for (var i = 0; i < chips.length; i++) {
      if (chips[i].getAttribute("data-filter") === slug) {
        return chips[i].firstChild ? chips[i].firstChild.textContent : slug;
      }
    }
    return slug;
  }

  function filterFromHash() {
    var h = "";
    try {
      h = decodeURIComponent(window.location.hash.replace(/^#/, ""));
    } catch (e) {
      h = "";
    }
    return slugs.indexOf(h) >= 0 ? h : "all";
  }

  function plural(n) {
    return n + (n === 1 ? " photo" : " photos");
  }

  function applyFilter(filter, announce) {
    var count = 0;
    albums.forEach(function (a) {
      var n = parseInt(a.getAttribute("data-count"), 10) || 0;
      /* "All" shows albums that have photos (or every album while none do). */
      var show = filter === "all" ? n > 0 || total === 0 : a.getAttribute("data-album") === filter;
      a.hidden = !show;
      if (show) count += n;
    });
    chips.forEach(function (c) {
      c.setAttribute("aria-pressed", c.getAttribute("data-filter") === filter ? "true" : "false");
    });
    if (announce && status) {
      status.textContent = filter === "all"
        ? "Showing all albums, " + plural(count) + "."
        : "Showing " + titleOf(filter) + ", " + plural(count) + ".";
    }
  }

  function setHash(filter) {
    var url = filter === "all"
      ? window.location.pathname + window.location.search
      : "#" + encodeURIComponent(filter);
    try {
      window.history.replaceState(null, "", url);
    } catch (e) {
      /* replaceState can throw in sandboxed frames; the filter still works. */
    }
  }

  if (filterBar && chips.length) {
    filterBar.hidden = false;
    chips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        var f = chip.getAttribute("data-filter");
        applyFilter(f, true);
        setHash(f);
      });
    });
    window.addEventListener("hashchange", function () {
      applyFilter(filterFromHash(), true);
    });
    applyFilter(filterFromHash(), false);
  }

  /* ------------------------------------------------------------------ viewer */
  var dialog = document.querySelector("[data-lightbox]");
  if (!dialog || typeof dialog.showModal !== "function") return; /* links keep working */

  var stage = dialog.querySelector("[data-lb-stage]");
  var img = document.createElement("img"); /* created here: the markup has no empty <img> */
  img.className = "lightbox__img";
  img.alt = "";
  img.decoding = "async";
  img.draggable = false;
  stage.appendChild(img);
  var textEl = dialog.querySelector("[data-lb-text]");
  var metaEl = dialog.querySelector("[data-lb-meta]");
  var counter = dialog.querySelector("[data-lb-counter]");
  var live = dialog.querySelector("[data-lb-status]");
  var btnClose = dialog.querySelector("[data-lb-close]");
  var btnPrev = dialog.querySelector("[data-lb-prev]");
  var btnNext = dialog.querySelector("[data-lb-next]");

  var items = [];     /* thumbnail buttons in the current sequence */
  var index = 0;
  var opener = null;  /* thumbnail to return focus to */
  var token = 0;      /* ignores late image loads after navigating on */

  /* Turn each thumbnail link into a button that opens the viewer. */
  $all("a.gallery-item__link", root).forEach(function (a) {
    var b = document.createElement("button");
    b.type = "button";
    b.className = a.className;
    b.setAttribute("aria-haspopup", "dialog");
    b.setAttribute("data-full", a.href);
    ["data-webp", "data-width", "data-height", "data-caption", "data-meta", "style"].forEach(function (k) {
      if (a.hasAttribute(k)) b.setAttribute(k, a.getAttribute(k));
    });
    while (a.firstChild) b.appendChild(a.firstChild);
    a.parentNode.replaceChild(b, a);
    b.addEventListener("click", function () {
      open(b);
    });
  });

  function visibleItems() {
    return $all(".gallery-item__link", root).filter(function (b) {
      var album = b.closest ? b.closest("[data-album]") : null;
      return !(album && album.hidden);
    });
  }

  function sources(b) {
    var thumb = b.querySelector("img");
    return {
      webp: b.getAttribute("data-webp") || "",
      full: b.getAttribute("data-full"),
      thumb: thumb ? thumb.currentSrc || thumb.src : "",
      alt: thumb ? thumb.alt : ""
    };
  }

  function preload(i) {
    if (items.length < 2) return;
    var b = items[(i + items.length) % items.length];
    var s = sources(b);
    var pre = new Image();
    pre.decoding = "async";
    pre.src = s.webp || s.full;
  }

  function show(i) {
    var n = items.length;
    if (!n) return;
    index = (i + n) % n;
    var b = items[index];
    var s = sources(b);
    var w = parseInt(b.getAttribute("data-width"), 10);
    var h = parseInt(b.getAttribute("data-height"), 10);
    var caption = b.getAttribute("data-caption") || "";
    var meta = b.getAttribute("data-meta") || "";
    var mine = ++token;

    if (w && h) {
      img.width = w;
      img.height = h;
    } else {
      img.removeAttribute("width");
      img.removeAttribute("height");
    }
    img.alt = s.alt;
    img.src = s.thumb || s.full; /* already cached: shows at once, then sharpens */

    var full = new Image();
    full.decoding = "async";
    full.onload = function () {
      if (mine === token) img.src = full.src;
    };
    full.onerror = function () {
      if (full.src !== s.full && s.full) full.src = s.full; /* no WebP support: JPEG */
    };
    full.src = s.webp || s.full;

    textEl.textContent = caption;
    metaEl.textContent = meta;
    counter.textContent = n > 1 ? index + 1 + " / " + n : "";
    btnPrev.hidden = btnNext.hidden = n < 2;
    if (live) {
      live.textContent = "Photo " + (index + 1) + " of " + n + (caption ? ": " + caption : "");
    }
    preload(index + 1);
    preload(index - 1);
  }

  function open(b) {
    items = visibleItems();
    var i = items.indexOf(b);
    if (i < 0) {
      items = [b];
      i = 0;
    }
    opener = b;
    show(i);
    document.documentElement.classList.add("lightbox-open");
    dialog.showModal();
    btnClose.focus();
  }

  function close() {
    if (dialog.open) dialog.close();
  }

  dialog.addEventListener("close", function () {
    document.documentElement.classList.remove("lightbox-open");
    token++;
    if (live) live.textContent = "";
    if (opener && document.contains(opener)) opener.focus();
  });

  btnClose.addEventListener("click", close);
  btnPrev.addEventListener("click", function () { show(index - 1); });
  btnNext.addEventListener("click", function () { show(index + 1); });

  dialog.addEventListener("keydown", function (e) {
    var key = e.key;
    if (key === "ArrowRight" || key === "Right") {
      e.preventDefault();
      show(index + 1);
    } else if (key === "ArrowLeft" || key === "Left") {
      e.preventDefault();
      show(index - 1);
    } else if (key === "Home") {
      e.preventDefault();
      show(0);
    } else if (key === "End") {
      e.preventDefault();
      show(items.length - 1);
    } else if (key === "Tab") {
      /* Keep focus on the viewer's own controls. */
      var f = [btnClose, btnPrev, btnNext].filter(function (el) { return !el.hidden; });
      var at = f.indexOf(document.activeElement);
      e.preventDefault();
      var next = e.shiftKey ? (at <= 0 ? f.length - 1 : at - 1) : (at + 1) % f.length;
      f[next].focus();
    }
  });

  /* Click on the dark area around the photo closes the viewer. */
  var swiped = false;
  dialog.addEventListener("click", function (e) {
    if (swiped) {
      swiped = false;
      return;
    }
    var t = e.target;
    if (t === dialog || t === stage || (t.classList && (t.classList.contains("lightbox__frame") || t.classList.contains("lightbox__figure")))) {
      close();
    }
  });

  /* Swipe left/right (40px or more, mostly horizontal) on touch screens. */
  var startX = 0;
  var startY = 0;
  var tracking = false;
  stage.addEventListener("pointerdown", function (e) {
    if (e.pointerType === "mouse" || items.length < 2) return;
    tracking = true;
    startX = e.clientX;
    startY = e.clientY;
  });
  stage.addEventListener("pointerup", function (e) {
    if (!tracking) return;
    tracking = false;
    var dx = e.clientX - startX;
    var dy = e.clientY - startY;
    if (Math.abs(dx) >= 40 && Math.abs(dx) > Math.abs(dy) * 1.2) {
      swiped = true;
      window.setTimeout(function () { swiped = false; }, 400);
      show(dx < 0 ? index + 1 : index - 1);
    }
  });
  stage.addEventListener("pointercancel", function () {
    tracking = false;
  });
})();
