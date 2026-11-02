/* blog.js: progressive extras for blog posts. Ownership: blog.
   Loaded by _layouts/post.html (front matter `scripts`). Without it, posts work the same,
   minus these two conveniences:
     1. a "#" link on each h2/h3/h4 that has an id, shown on hover, for copying a section link.
        It is hidden from assistive tech and the tab order (aria-hidden, tabindex -1), so it does
        not become part of the heading's name; the Contents box already links every section;
     2. a "Copy" button on each code block, announced through an aria-live region. */
(function () {
  "use strict";

  var body = document.querySelector(".post-body");
  if (!body) return;

  /* ---- 1. Heading anchors ---- */
  var heads = body.querySelectorAll("h2[id], h3[id], h4[id]");
  for (var i = 0; i < heads.length; i++) {
    var h = heads[i];
    if (h.querySelector(".post-anchor")) continue;
    var a = document.createElement("a");
    a.className = "post-anchor";
    a.href = "#" + h.id;
    a.setAttribute("aria-hidden", "true");
    a.tabIndex = -1;
    a.textContent = "#";
    h.appendChild(a);
  }

  /* ---- 2. Copy buttons ---- */
  var blocks = body.querySelectorAll("div.highlighter-rouge, figure.highlight");
  if (!blocks.length) return;

  var live = document.createElement("p");
  live.className = "visually-hidden";
  live.setAttribute("aria-live", "polite");
  live.setAttribute("role", "status");
  body.appendChild(live);

  function announce(msg) {
    live.textContent = "";
    window.setTimeout(function () { live.textContent = msg; }, 50);
  }

  function fallbackCopy(text) {
    var ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed";
    ta.style.top = "0";
    ta.style.left = "-9999px";
    document.body.appendChild(ta);
    ta.select();
    var ok = false;
    try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
    document.body.removeChild(ta);
    return ok;
  }

  function copyText(text, done) {
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(
        function () { done(true); },
        function () { done(fallbackCopy(text)); }
      );
    } else {
      done(fallbackCopy(text));
    }
  }

  function addButton(block) {
    var pre = block.querySelector("pre");
    if (!pre || block.querySelector(".code-copy")) return;
    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "code-copy";
    var label = document.createElement("span");
    label.textContent = "Copy";
    var hidden = document.createElement("span");
    hidden.className = "visually-hidden";
    hidden.textContent = " code";
    btn.appendChild(label);
    btn.appendChild(hidden);
    var timer = null;

    btn.addEventListener("click", function () {
      var code = pre.querySelector("code") || pre;
      var text = code.textContent.replace(/\n$/, "");
      copyText(text, function (ok) {
        label.textContent = ok ? "Copied" : "Copy failed";
        btn.setAttribute("data-state", ok ? "done" : "error");
        announce(ok ? "Code copied to clipboard" : "Copy failed. Select the code and copy it by hand.");
        window.clearTimeout(timer);
        timer = window.setTimeout(function () {
          label.textContent = "Copy";
          btn.removeAttribute("data-state");
        }, 2000);
      });
    });

    block.appendChild(btn);
  }

  for (var j = 0; j < blocks.length; j++) {
    /* figure.highlight inside a div.highlighter-rouge would be counted twice; skip the inner one. */
    if (blocks[j].parentElement && blocks[j].parentElement.closest(".highlighter-rouge")) continue;
    addButton(blocks[j]);
  }
})();
