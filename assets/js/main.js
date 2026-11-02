/* main.js: theme toggle. Ownership: core.
   The inline script in _includes/head.html has already applied a stored theme
   (html[data-theme]), set the browser bar color for it, and swapped html.no-js for html.js
   before first paint. The nav needs no script: below 640px it is a wrapping row of links. */
(function () {
  "use strict";

  var root = document.documentElement;
  var KEY = "theme";
  var media = window.matchMedia ? window.matchMedia("(prefers-color-scheme: dark)") : null;

  function readStored() {
    try {
      var t = window.localStorage.getItem(KEY);
      return t === "light" || t === "dark" ? t : null;
    } catch (e) {
      return null;
    }
  }

  function writeStored(theme) {
    try {
      window.localStorage.setItem(KEY, theme);
    } catch (e) {
      /* Storage unavailable: the choice lasts for this page view only. */
    }
  }

  function currentTheme() {
    var t = root.getAttribute("data-theme");
    if (t === "light" || t === "dark") return t;
    return media && media.matches ? "dark" : "light";
  }

  function onMediaChange(handler) {
    if (!media) return;
    if (media.addEventListener) media.addEventListener("change", handler);
    else if (media.addListener) media.addListener(handler);
  }

  var toggle = document.getElementById("theme-toggle");
  var themeColor = document.querySelectorAll('meta[name="theme-color"]');

  function syncToggle() {
    var next = currentTheme() === "dark" ? "light" : "dark";
    if (toggle) {
      var label = "Switch to " + next + " theme";
      toggle.setAttribute("aria-label", label);
      toggle.setAttribute("title", label);
    }
  }

  /* Browser bar color = the page's --bg. With no stored choice, the two media-specific
     <meta name="theme-color"> tags in head.html already follow the system setting. */
  function syncThemeColor() {
    if (!root.hasAttribute("data-theme")) return;
    var bg = getComputedStyle(root).getPropertyValue("--bg").trim();
    if (!bg) return;
    for (var i = 0; i < themeColor.length; i++) {
      themeColor[i].setAttribute("content", bg);
    }
  }

  if (toggle) {
    toggle.addEventListener("click", function () {
      var next = currentTheme() === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      writeStored(next);
      syncToggle();
      syncThemeColor();
    });
    syncToggle();
    syncThemeColor();
    onMediaChange(function () {
      if (!readStored()) syncToggle();
    });
  }
})();
