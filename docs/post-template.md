---
# ---------------------------------------------------------------------------
# Post template. Copy this file to _posts/YYYY-MM-DD-short-slug.md (or to _drafts/short-slug.md
# while you work on it), fill it in, and delete the options you do not need. Full guide: docs/blog.md.
# _drafts/ is not built into the site and is listed in .gitignore, so drafts stay on this computer.
# The repository is public: anything you commit, even a future-dated post, can be read on GitHub.
# ---------------------------------------------------------------------------

# Required. Shown as the h1, in the browser tab, the feed and link previews.
title: "A plain, specific title"

# One sentence, under about 160 characters. Shown under the title, in the blog list,
# in link previews and as the feed summary.
description: "One sentence that says what the reader will learn."

# Tags: short, reusable, in the same spelling every time ("FEA", "LLM agents").
# Each tag gets a section on /blog/tags/.
tags: [Tag one, Tag two]

# Optional. The file name sets the date; add this only to give a time of day
# (America/New_York). A post dated in the future is not built into the site until then,
# but the file itself is public on GitHub as soon as it is pushed.
# date: 2026-11-15 09:00

# Optional. Shows "Updated <date>" under the title and updates the feed entry.
# last_modified_at: 2026-11-20

# Optional. true adds a "Contents" box built from the ## and ### headings.
# toc: true

# Optional. true loads KaTeX for this post only. Write math between double dollar signs (see below).
# Leave it off for posts without math, so readers do not download KaTeX.
# math: true

# Optional. Image under the title block. Keep files in assets/posts/<slug>/.
# Give the real pixel width and height so the page does not jump while it loads.
# cover:
#   src: /assets/posts/short-slug/cover.jpg
#   alt: "What the image shows, in one sentence."
#   width: 1600
#   height: 900
#   caption: "Optional caption. *Inline markdown* works."

# Optional. Image for link previews (Slack, LinkedIn). Without it the site card is used.
# A 1200 x 630 image works best; it can be the same file as the cover.
# image:
#   path: /assets/posts/short-slug/cover.jpg
#   width: 1600
#   height: 900

# Optional. false keeps a post in _posts/ out of the build.
# published: false
---

The first paragraph says what the post is about and why it matters. Keep it short.

## A section heading

Write in short paragraphs. Use `##` for sections and `###` for subsections; the
contents box lists both. Link with [text](https://example.com) and set numbers and
units with a non-breaking space, like 5&nbsp;mm, so they never split across lines.

### A subsection

- Lists work as usual.
- **Bold** marks a term the first time it appears.

> A blockquote, for a quotation or a key sentence from a source.

## Code

Fenced code with a language name gets syntax colors and a Copy button:

```python
def stress_ratio(sigma_max, yield_strength, safety_factor):
    return sigma_max / (yield_strength / safety_factor)
```

Code that contains double curly braces or a brace followed by a percent sign must be
wrapped in raw and endraw tags, or Jekyll will try to run it as Liquid.

## Math

Inline math sits between double dollar signs in a sentence: $$\sigma = F / A$$.
A display equation is a `$$` block with a blank line above and below:

$$
\sigma_{\text{vm}} = \sqrt{\tfrac{1}{2}\left[(\sigma_1-\sigma_2)^2 + (\sigma_2-\sigma_3)^2 + (\sigma_3-\sigma_1)^2\right]}
$$

Inside a table, write `\vert` instead of a pipe character.

## Tables

| Case | Load | Result |
| --- | --- | --- |
| A | 1&nbsp;kN | Passes |
| B | 2&nbsp;kN | Fails |

## Figures

Put images in `assets/posts/short-slug/` (resized, under about 400&nbsp;KB) and use the figure
include, on its own line with a blank line above and below. Add `class="wide"` for a wider figure.
The example below is commented out; remove the comment tags and point it at a real image.

{% comment %}
{% include blog/figure.html src="/assets/posts/short-slug/plot.png" alt="What the plot shows" width=1600 height=900 caption="Caption text." %}
{% endcomment %}

## Footnotes

A footnote marker goes in the text like this.[^note]

[^note]: The footnote text goes at the end of the file. It is listed under the post.
