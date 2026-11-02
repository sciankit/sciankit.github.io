# Design system: sciankit.github.io

How the site is put together, which files belong to whom, and the CSS classes to build pages with.
Jekyll ignores this file (it is in `exclude:`).

## 1. Rules for everyone who edits the site

1. **Write only in your own files** (section 2). If you need a change in a core file, ask for it; do not edit it.
2. **CSS goes in your own stylesheet.** All four stylesheets load on every page, in this order:
   `main.css` (core), `pages.css`, `blog.css`, `gallery.css`. Prefix your selectors with your area
   (`.research-…`, `.post-…`, `.gallery-…`, `.lightbox-…`) so they cannot leak.
3. **Tokens, not raw colors.** Use `var(--text)`, `var(--muted)`, `var(--accent)` and the other tokens in
   section 3. Do not write hex values in section CSS: the dark theme only works through tokens.
   The one exception is the lightbox backdrop and its caption, which use `var(--overlay)` and white text in
   both themes.
4. **`relative_url` on every internal path**: `{{ '/blog/' | relative_url }}`,
   `{{ site.data.profile.cv.pdf | relative_url }}`. External `https://` URLs are used as they are.
5. **Public-content rules** (the site and this repository are public): nothing that is not in `_data/` or the
   CV sources; no private contact details (phone, street address), grades, reference contacts, or personal
   or administrative status; unpublished manuscripts are described in words only (no numbers, PDFs or
   figures).
6. **Plain copy:** first person, short sentences, concrete nouns, no hype words, no emoji.
7. **Dates:** show `date_label` / `period` from `_data` ("Oct 2026"). Post dates use `"%-d %b %Y"` ("31 Oct 2026").
   Never mix formats. Jekyll's `date` filter cannot parse `"YYYY-MM"`.
8. **External links** get the marker `<span class="ext" aria-hidden="true">&#8599;</span>`. No `target="_blank"`.
9. **Images:** always `width`, `height` and `alt` (`alt=""` only when decorative). Thumbnails 800px on the long
   edge, full size 2000px, JPEG quality about 80, EXIF and GPS removed, under 400 KB.
10. **Motion:** only the effects in section 3.4, and none under `prefers-reduced-motion: reduce`.
11. **Check before you finish:** build, link check, and screenshots at 1440, 390 and 360 px in light and dark
    (commands in README.md). `--strict` must pass: no console errors, no horizontal scroll.

## 2. File ownership

| Area | Files |
|---|---|
| **Core** (design system, frame, home) | `_config.yml` (except the blog block), `Gemfile`, `.gitignore`, `_layouts/default.html`, `_layouts/page.html`, `_layouts/home.html`, `_includes/head.html`, `_includes/header.html`, `_includes/footer.html`, `_includes/icon.html`, `_includes/news-item.html`, `assets/css/main.css`, `assets/js/main.js`, `index.html`, `assets/img/favicon.svg`, `favicon-32.png`, `apple-touch-icon.png`, `og.jpg`, `DESIGN.md`, `README.md` |
| **Pages** (Research, Publications, Projects, CV, 404) | `research.html`, `publications.html`, `projects.html`, `cv.html`, `404.html`, `assets/css/pages.css`, `_includes/pages/*.html`, `assets/js/pages.js` if needed |
| **Blog** | `_config.yml` block between `# --- blog ---` and `# --- end blog ---`, `_layouts/post.html`, `blog/` (index, tag pages), `_posts/`, `_drafts/` (git-ignored), `docs/post-template.md`, `_includes/latest-posts.html`, `_includes/blog/*.html`, `assets/css/blog.css`, `assets/js/blog.js`, `assets/img/blog/`, `docs/blog.md` |
| **Gallery** | `photos/`, `_data/photos.yml`, `_includes/photo-strip.html`, `_includes/gallery/*.html`, `assets/css/gallery.css`, `assets/js/gallery.js`, `assets/photos/`, `docs/photos.md`, helper scripts under `scripts/` (excluded from the build) |
| **Content** | `_data/*.yml` except `photos.yml`, `_data/README.md`, `assets/cv/Ankit_Bansal_CV.pdf` |

A stub page may be renamed from `.md` to `.html` by its owner (keep the `permalink`). In a `.md` page, kramdown
treats lines indented by 4+ spaces as code, so Liquid-generated HTML there must not be indented; most data-driven
pages are easier as `.html`.

### Contracts other areas rely on

- **Anchors.** The home page links to `/projects/#<slug>` (every featured project in `_data/projects.yml`)
  and `/research/#<slug>` (every featured theme in `_data/research.yml`: `gc-qeq`, `constant-potential-dft`).
  News items link to `/publications/#<id>` and `/publications/#patent-<number>`. Give each project and
  research theme `id="<slug>"`. Keep `id="patents"` on the CV's patent list.
- **`_includes/latest-posts.html`** and **`_includes/photo-strip.html`** are included near the end of the home
  page, inside the 60rem home container. Each must output either nothing (no posts / no photos) or exactly one
  section in this shape. Like every home section, the arrow link goes in a `.section-foot` row after the
  content, not in the heading row:

  ```html
  <section class="section" aria-labelledby="writing-title">
    <div class="section-head">
      <h2 class="eyebrow" id="writing-title">Recent writing</h2>
    </div>
    ...
    <div class="section-foot">
      <a class="arrow-link" href="{{ '/blog/' | relative_url }}">All posts <span class="arrow" aria-hidden="true">&rarr;</span></a>
    </div>
  </section>
  ```
  Use `id="photos-title"` and "Photos" / "All photos" for the photo strip.
- **Nav** comes from `site.nav` in `_config.yml`: Research, Publications, Projects, Blog, Photos, CV. A page is
  marked `aria-current="page"` when its URL equals the item's URL, and `aria-current="true"` when it is below it
  (so a post under `/blog/` highlights Blog). There is no menu button: below 640px the links wrap onto a
  second header row, visible without JavaScript.

## 3. Tokens (`:root` in main.css)

### 3.1 Color

Ratios are WCAG 2.x contrast against `--bg` / `--surface`.

| Token | Light | Dark | Use |
|---|---|---|---|
| `--bg` | `#ffffff` | `#0b141a` | page background |
| `--surface` | `#f3f6f8` | `#121e26` | code, tags, notes, placeholders |
| `--text` | `#000e17` (19.5 / 18.0) | `#e3eaee` (15.3 / 13.9) | body text, titles |
| `--muted` | `#4d5b66` (7.0 / 6.4) | `#9eafba` (8.2 / 7.5) | meta, dates, captions, nav |
| `--border` | `#d9e1e7` | `#26353f` | hairlines, card borders |
| `--border-strong` | `#b7c4cd` | `#3a4d5a` | table header rule, hovered outlines |
| `--accent` | `#01415f` (10.9) | `#7cc4e4` (9.6) | arrow links, dots, primary button, badges |
| `--accent-hover` | `#015f87` (7.0) | `#a8dbf1` (12.5) | hover state of accent and links |
| `--accent-soft` | `#e4eef3` | `#15303d` | badge background (accent text on it: 9.3 / 7.1) |
| `--link` | `#01557c` (8.1) | `#8fcdea` (10.7) | body links (always underlined) |
| `--focus` | `#1478b0` | `#5fb8e0` | focus ring |
| `--on-accent` | `#ffffff` | `#0b141a` | text on `--accent` |
| `--overlay` | `rgb(0 14 23 / .92)` | same | lightbox backdrop |
| `--shadow-1`, `--shadow-2` | soft shadows | `none` | card rest / card hover (dark mode changes the border instead) |
| `--scroll-shade` | `rgb(0 14 23 / .16)` | `rgb(0 0 0 / .55)` | edge shadow on code blocks and display math that scroll sideways |
| `--img-filter` | `none` | `brightness(.92)` | apply to photos: `filter: var(--img-filter)`. |
| `--code-comment` … `--code-name` | see main.css | see main.css | Rouge token colors |

Dark values apply when the OS prefers dark and the visitor has not picked light
(`@media screen and (prefers-color-scheme: dark) { :root:not([data-theme="light"]) }`; `screen`, so printing
from a dark-mode computer still gives dark text on white), or when the visitor picked dark
(`:root[data-theme="dark"]`). The toggle stores `"light"`/`"dark"` in `localStorage.theme`; the inline head
script and `main.js` also set `<meta name="theme-color">` to the chosen theme's `--bg`.

Chemical formulas: `_data` keeps Unicode subscripts (CO₂, MoS₂, R₀), and templates turn them into
`<sub>` when they print the text (`| replace: "₂", "<sub>2</sub>"`), because the web fonts have no
subscript digits. Do the same in any new template that prints such text.

### 3.2 Type

Fonts: **Lato** 400/400i/700 (all interface text), **JetBrains Mono** 400 (dates, code, numbers),
**Source Serif 4** 400/400i/600 (blog post body only; loaded when the page or layout sets `serif: true`).
Use `var(--font-sans)`, `var(--font-mono)`, `var(--font-serif)`.

| Token | Value | Use |
|---|---|---|
| `--fs-hero` | `clamp(2.125rem, 1.5rem + 2.4vw, 2.75rem)` | home name |
| `--fs-h1` | `clamp(1.875rem, 1.5rem + 1.5vw, 2.25rem)` | page titles |
| `--fs-h2` | 1.5rem | section titles, post h2 |
| `--fs-h3` | 1.125rem | entry and card titles |
| `--fs-lede` | 1.25rem | page lede, hero role |
| `--fs-body` | 1.0625rem (line-height 1.6) | body |
| `--fs-post` | 1.125rem | post body (serif, line-height 1.7) |
| `--fs-ui` | 0.9375rem | nav, buttons, card text |
| `--fs-meta` | 0.875rem | meta lines, captions, footer |
| `--fs-eyebrow` | 0.8125rem | uppercase labels |
| `--fs-mono` | 0.8125rem | mono dates |
| `--fs-code` | 0.875rem | code blocks |
| `--fs-tag` | 0.75rem | tags, badges |

Body text is capped at `--measure` (68ch).

### 3.3 Space, width, shape

- Space: `--s1` … `--s9` = 0.25, 0.5, 0.75, 1, 1.5, 2, 3, 4, 6 rem. Sections are `--section-gap` apart
  (3rem, 4rem from 640px).
- Gutter `--gutter`: 1rem, 1.5rem from 640px, 2rem from 1024px (built into `.container`).
- Widths: `--w-prose` 42rem (posts), `--w-page` 60rem (most pages), `--w-wide` 75rem (photos).
- Breakpoints: 640, 768, 1024px. Write mobile-first `@media (min-width: …)`. The header becomes a single sticky
  row from 640px; below that it has two rows (name and theme toggle, then the wrapping nav links).
- **Meta column:** every "meta | content" layout on inner pages (dated lists, timeline, research themes,
  projects, manuscripts, patents, CV awards and skills) uses `grid-template-columns: var(--meta-col) minmax(0, 1fr)`
  and `column-gap: var(--meta-gap)` (9.5rem and 2rem) from 640px, so content starts at the same x on every
  page. Below 640px the meta sits above the content.
- Radius: `--r-sm` 4px (code, tags, thumbnails, buttons), `--r-md` 8px (cards, notes, TOC), `--r-lg` 12px, `--r-pill`.

### 3.4 Motion

`--dur` 160ms, `--ease` (ease-out). Transition only color, border-color, background-color, box-shadow and
transform. Allowed: card lift 2px, arrow nudge 3px, thumbnail scale 1.02, lightbox fade/scale .98→1.
Theme changes are instant. main.css turns all transitions off under `prefers-reduced-motion: reduce`;
add `transform: none` for any hover transform you introduce.

## 4. Layouts and front matter

- **`default`**: `<html>`, head, skip link, header, `<main id="main">`, footer. Hooks:
  - `body_class: "…"`: extra class on `<body>` (body also gets `layout-<name>`).
  - `scripts: ["/assets/js/blog.js"]`: extra same-origin scripts (deferred, after main.js). Works in a page's
    front matter or in a layout's front matter.
  - `math: true`: loads KaTeX 0.16.47 (pinned, with SRI) and renders `\( \)`, `\[ \]` and `$$ $$` inside `#main`.
  - `serif: true`: also loads Source Serif 4. The post layout should keep `serif: true` in its front matter.
  - `image:` overrides the default social card (`/assets/img/og.jpg`, 1200×630).
- **`page`**: `<article class="page container container--{width}">` with a `.page-header` (optional `eyebrow`,
  `h1.page-title`, optional `lede`) and `<div class="page-body prose">`.
  - `width: prose | page | wide` (default `page`).
  - `prose: false` drops `.prose` from the body (use it on data-driven pages).
  - `description` is for meta tags only and is not shown. Use `lede` for a visible intro (first person).
- **`home`**: wraps `index.html` in `.home.container.container--page`.
- **`post`**: owned by the blog. Keep `layout: default` and `serif: true` in its front matter. The template
  for new posts is `docs/post-template.md`; `_drafts/` is git-ignored because the repository is public.

## 5. Components (main.css)

### Containers and sections

```html
<div class="container">…</div>                    <!-- 60rem + gutters -->
<div class="container container--prose">…</div>   <!-- 42rem -->
<div class="container container--wide">…</div>    <!-- 75rem -->

<section class="section" aria-labelledby="x-title">
  <div class="section-head">
    <h2 class="eyebrow" id="x-title">News</h2>          <!-- home-style label heading -->
    <a class="arrow-link" href="…">All news <span class="arrow" aria-hidden="true">&rarr;</span></a>
  </div>
  …
  <div class="section-foot"><a class="arrow-link" href="…">More <span class="arrow" aria-hidden="true">&rarr;</span></a></div>
</section>

<h2 class="section-title">Manuscripts</h2>          <!-- inner-page section heading, 1.5rem -->
<h3 class="subsection-title">Presentations</h3>
<p class="eyebrow">Hackathon · Oct 2026</p>          <!-- small uppercase label -->
```

### Icons

```liquid
{% include icon.html name="github" %}               {# 16px, aria-hidden #}
{% include icon.html name="arrow" px=20 class="x" %}
```
Names: `github linkedin email rss sun moon menu close arrow external download file calendar tag award chevron pin`.
Icons are decorative; always pair them with visible text. The size parameter is `px` (not `size`: `include.size`
is the number of parameters in Liquid).

### Links and buttons

```html
<a href="…">Body link</a>                                    <!-- underlined, 1px; 2px on hover -->
<a class="link-plain" href="…">Title link</a>                <!-- no underline until hover -->
<a class="icon-link" href="…">{% include icon.html name="github" %}GitHub</a>
<a href="https://…">Code<span class="ext" aria-hidden="true">&#8599;</span></a>

<a class="btn" href="…">{% include icon.html name="file" %}Paper</a>           <!-- outline -->
<a class="btn btn--primary" href="…">{% include icon.html name="download" %}Download CV</a>
<a class="btn btn--sm" href="…">Code</a>
<ul class="btn-row"><li>…</li></ul>                         <!-- wrapping row of buttons -->

<a class="arrow-link" href="…">All posts <span class="arrow" aria-hidden="true">&rarr;</span></a>
<a class="arrow-link arrow-link--back" href="…"><span class="arrow" aria-hidden="true">&larr;</span> All posts</a>
```
Primary buttons are for "Download CV" only.

### Tags, badges, notes

```html
<ul class="tag-list"><li class="tag">FEA</li><li><a class="tag" href="…">ML</a></li></ul>
<span class="badge">Under review</span>                  <!-- status: accent-soft -->
<span class="badge badge--award">{% include icon.html name="award" %}Best Poster Award</span> <!-- award: accent-soft + ribbon icon -->
<span class="badge badge--outline">Team</span>
<p class="note">A boxed aside.</p>
```
The type of a talk or poster ("Poster", "Talk") is plain muted text before any award badge, on every page.
A status line such as "Code is not public yet." is muted meta text with a 14px `lock` icon (`.card__note`,
`.proj__note`), not a box.

### Cards

The title link stretches over the whole card; links in `.card__links` stay clickable above it.

```html
<ul class="card-grid">  <!-- 1 col, 2 from 768px (home "Selected work": 2 research + 2 agent cards);
                             card-grid--3 adds 3 cols from 1024px (404 page) -->
  <li>
    <article class="card card--link" id="stressloop">
      <div class="card__media"><img src="…" width="…" height="…" alt="…"></div>   <!-- optional 16:9 -->
      <p class="card__eyebrow">Personal project · Oct 2026</p>
      <h3 class="card__title"><a class="card__link" href="…">StressLoop</a></h3>
      <p class="card__text">One or two sentences.</p>
      <div class="card__footer">
        <ul class="tag-list">…</ul>
        <ul class="card__links"><li><a href="…">Code<span class="visually-hidden"> for StressLoop</span><span class="ext" aria-hidden="true">&#8599;</span></a></li></ul>
      </div>
    </article>
  </li>
</ul>
```
Drop `card--link` and `card__link` for a card that is not itself a link (no hover lift).

### Dated list (meta | content)

```html
<ol class="dated-list">                         <!-- 6rem date column below 640px, --meta-col from 640px -->
  <li>
    <time class="dated-list__date" datetime="2026-05">May 2026</time>
    <div>…</div>
  </li>
</ol>
```
Modifiers: `--wide` (8rem column) and `--blog` (7.5rem) only matter below 640px; `--divided` (rules between
rows, 1.25rem padding), `--stack` (date above the content below 640px). Combine them: `class="dated-list dated-list--blog dated-list--divided dated-list--stack"`.

### Entry (publications, experience, education)

```html
<ol class="entry-list">
  <li class="entry" id="ms-gcqeq">
    <div class="entry__head">
      <span class="badge">In preparation</span>
      <h3 class="entry__title">Grand-Canonical Machine-Learned Interatomic Potential …</h3>
    </div>
    <p class="entry__authors"><span class="self">A. Bansal</span>, S. Cha, V. Fung, G. Hu</p>
    <p class="entry__meta"><span class="entry__venue">Journal</span>, 2026</p>
    <p class="entry__desc">One sentence in words, no numbers for unpublished work.</p>
    <ul class="entry__bullets"><li>…</li></ul>
    <ul class="entry__links"><li><a class="btn btn--sm" href="…">Code</a></li></ul>
  </li>
</ol>
```
`.entry__org` sets an organization in regular weight next to a bold title: `<h3 class="entry__title">Partner · <span class="entry__org">Innovante</span></h3>`.

### Timeline (experience, education)

```html
<ol class="timeline">
  <li class="timeline__item">
    <p class="timeline__date">Aug 2024 – present</p>
    <div class="timeline__body">
      <h3 class="entry__title">Graduate Researcher · <span class="entry__org">Georgia Tech</span></h3>
      <p class="entry__meta">Atlanta, GA</p>
      <ul class="entry__bullets"><li>…</li></ul>
    </div>
  </li>
</ol>
```
From 640px: a right-aligned date column (`--meta-col`, one line), then a 1px line with 7px accent dots. Below
640px the date sits above the entry on the line.

### On-page nav

`<nav class="pages-toc"><ul><li><a href="#x">Manuscripts <span class="pages-count">5</span></a></li>…</ul></nav>`
renders as a plain muted text row separated by middots. It jumps to sections; pill-shaped chips are kept for
real filters (the Photos album chips).

### Disclosure

```html
<details class="disclosure">
  <summary>Older news (8) {% include icon.html name="chevron" %}</summary>
  <div class="disclosure__body">…</div>
</details>
```

### Prose and code

`.prose` (added by the page layout) styles markdown: paragraph rhythm, h2/h3 spacing, lists, blockquote
(3px accent rule), tables (scroll on overflow), `figure`/`figcaption`, inline code and Rouge-highlighted code
blocks (`div.highlighter-rouge > div.highlight > pre`). Code blocks and KaTeX display math scroll horizontally,
with a `--scroll-shade` edge shadow on the side that has more to see. In posts, code blocks widen to 52rem from
1024px (like `figure.wide`); keep code lines to about 72 characters so they rarely scroll. Post-specific
styles (serif body, heading anchors, TOC box, copy button) belong in blog.css.

### Utilities

`.visually-hidden`, `.list-reset`, `.flow` (vertical rhythm; set `--flow-space`), `.lede`, `.meta`, `.muted`,
`.mono`, `.small`, `.measure`, `.nowrap`, `.surface` (boxed surface panel), `.mt-0/2/4/5/6`.

### Home-only classes (core)

`.hero*`, `.focus-grid`, `.focus*`, `.news-text`, `.news-more`, `.steps`, `.step*`. From 768px the focus
columns and the Background steps use `grid-template-rows: subgrid`, so titles, text and links line up across
columns even when one title wraps.

## 6. Accessibility checklist

- One `h1` per page; headings in order (h2 sections, h3 items).
- Landmarks come from the frame (`header`, `nav[aria-label=Main]`, `main#main`, `footer`). Use `<section aria-labelledby>`
  for page sections.
- Visible focus: the global `:focus-visible` ring; do not remove outlines without a replacement.
- Repeated link text ("Code", "Paper") gets hidden context: `<span class="visually-hidden"> for StressLoop</span>`.
- Body links stay underlined. Do not signal meaning by color alone.
- Interactive targets at least 40×40px on touch layouts where possible, and never under 24px tall (WCAG 2.2);
  small text links in rows get `display: inline-block; padding-block: .25rem`.
- Decorative helper links (the "#" heading anchors in posts) are `aria-hidden` and `tabindex="-1"`, so they do
  not join a heading's accessible name.

## 7. Liquid and Jekyll gotchas

- Never use `path` as a front matter key (Jekyll reserves `page.path`); also avoid `url`, `id`, `content`,
  `date`, `categories`, `tags` on pages unless you mean Jekyll's meaning.
- `include.size` is the number of include parameters. Name size parameters something else (`px`).
- Inline markdown from `_data`: `{{ x | markdownify | remove: '<p>' | remove: '</p>' | strip }}`. Plain fields: `| escape`.
- `where` on booleans works: `site.data.projects | where: "featured", true`.
- Wrap code samples containing `{{` or `{%` in `{% raw %}…{% endraw %}`.
- GitHub Pages runs Jekyll 3.10 in safe mode: only whitelisted plugins, no custom Ruby, no Sass build.
