# Writing a blog post

How to write, preview and publish a post on <https://sciankit.github.io/blog/>.
This folder (`docs/`) is not built into the site, but it is part of the public GitHub repository,
so anyone can read it there.

## Quick start

1. Copy `docs/post-template.md` to `_posts/YYYY-MM-DD-short-slug.md`: today's date, then a short slug in
   lowercase words joined by hyphens. If the post does not appear, check that the date is not in the future
   (`future: false` skips such posts without a warning; preview them with `--future`).
2. Fill in `title`, `description` and `tags`, delete the options you do not need, and write the post.
3. Preview it locally (below), then commit and push. GitHub Pages rebuilds the site in a minute or two.

The post appears at `/blog/YYYY/short-slug/`, at the top of `/blog/`, under each of its tags on
`/blog/tags/`, in "Recent writing" on the home page (newest 3) and in the RSS feed at `/feed.xml`.

## File names and URLs

| You write | It becomes |
| --- | --- |
| `_posts/2026-11-15-short-slug.md` | `https://sciankit.github.io/blog/2026/short-slug/` |
| `_drafts/short-slug.md` | Not built into the site, and kept out of git by `.gitignore`. Shown only in a local preview with `--drafts` |

- The date in the file name is the post date. Do not change the slug after publishing: it is the URL.
- A post dated in the future is not built until that date (and the next push or rebuild after it). The file
  itself is public on GitHub as soon as you push it.
- Do not commit a post with unpublished results, even with a future date: the repository is public.
- The URL pattern is `permalink: /blog/:year/:title/` in the blog block of `_config.yml`.

## Front matter

Every option is shown, with comments, in `docs/post-template.md`.

| Key | Required | What it does |
| --- | --- | --- |
| `title` | yes | The h1, browser tab, feed title and link-preview title |
| `description` | yes | One sentence (under about 160 characters) under the title, in the blog list, link previews and the feed summary |
| `tags` | no | List such as `[FEA, LLM agents]`. Each tag gets a section on `/blog/tags/` at `#<tag-slug>` (`LLM agents` becomes `#llm-agents`). Reuse existing spellings. Avoid a tag whose slug is an id the page already uses (`main`, `site-nav`) |
| `toc` | no | `true` adds a "Contents" box listing the `##` and `###` headings. Mark a heading to leave out with `{: .no_toc}` on the line under it |
| `math` | no | `true` loads KaTeX on this post only |
| `last_modified_at` | no | Date of a real revision, such as `2026-11-20`. Shows "Updated 20 Nov 2026" and updates the feed and search-engine data |
| `cover` | no | Image under the title block: `src`, `alt`, `width`, `height`, optional `caption` |
| `image` | no | Link-preview image (`path`, `width`, `height`). Without it the site card `assets/img/og.jpg` is used |
| `date` | no | Only to add a time of day, such as `2026-11-15 09:00` (Eastern time) |
| `published` | no | `false` keeps a file in `_posts/` out of the build |

The layout (`post`) is set automatically for everything in `_posts/`.
Reading time is the word count divided by 200 (`blog.words_per_minute` in `_config.yml`), at least 1 minute.

## Writing

The rules for the whole site apply to posts (see `DESIGN.md`, section 1):

- First person, short sentences, concrete nouns. No hype words and no emoji.
- Only facts you can stand behind. For unpublished manuscripts, describe results in words only: no numbers,
  figures or PDFs.
- No private contact details (phone, street address), grades, reference contacts, or personal or
  administrative status.
- Put a non-breaking space between a number and its unit, `5&nbsp;mm`, so they stay on one line.
- Use `##` for sections and `###` below them. The post title is the only h1, so never use `#` in the body.

## Images

Keep each post's images in its own folder: `assets/posts/<slug>/` (the slug from the file name).

Before you add a photo or plot:

- Resize: about 1600 px wide for a normal figure, 2000 px for a wide one. Keep each file under 400 KB.
- Use JPEG (quality about 80) for photos and PNG or SVG for plots and diagrams.
- Strip location and camera data (EXIF, GPS) from photos.

This command does all three for a photo (it uses Pillow through `uv`; saving without EXIF drops the metadata)
and prints the pixel size you need for `width` and `height`:

```sh
# from the repository root (your clone of sciankit.github.io)
mkdir -p assets/posts/short-slug
~/.local/bin/uv run --with pillow python - ~/Downloads/photo.jpg assets/posts/short-slug/photo.jpg <<'PY'
import sys
from PIL import Image, ImageOps
im = ImageOps.exif_transpose(Image.open(sys.argv[1])).convert("RGB")
im.thumbnail((1600, 1600))
im.save(sys.argv[2], quality=80, optimize=True)
print(im.size)
PY
```

Photo albums are separate: see `docs/photos.md`.

Add a figure with the include, on its own line with a blank line above and below:

```liquid
{% include blog/figure.html src="/assets/posts/short-slug/plot.png" alt="Mass falls with each iteration until the stress limit is reached" width=1600 height=900 caption="Mass per iteration for the wall bracket." %}
```

- `alt` says what the image shows, for readers who cannot see it.
- `caption` may use inline markdown.
- `class="wide"` makes the figure 52rem wide on large screens.

A plain markdown image also works. Give it a size, right after the closing parenthesis, so the page does not
jump while it loads: `![Alt text](/assets/posts/short-slug/plot.png){: width="1600" height="900"}`.

## Code

Fenced code blocks with a language name are highlighted (Rouge) in both themes and get a Copy button:

````markdown
```python
print("hello")
```
````

Common names: `python`, `bash`, `yaml`, `json`, `c`, `cpp`, `fortran`, `text`.

Jekyll runs Liquid before markdown. Code that contains `{{` or `{%` must be wrapped:

```liquid
{% raw %}
template = "{{ value }}"
{% endraw %}
```

## Math

Set `math: true` in the front matter. KaTeX (0.16.47 from cdn.jsdelivr.net) then renders the math on that post.

- Inline: double dollar signs inside a sentence, `the stress ratio $$r_\sigma$$ stays below 1`.
- Display: a `$$` block with a blank line above and below.

```markdown
$$
\sigma_{\text{vm}} = \sqrt{\tfrac{1}{2}\left[(\sigma_1-\sigma_2)^2 + (\sigma_2-\sigma_3)^2 + (\sigma_3-\sigma_1)^2\right]}
$$
```

- Single dollar signs are plain text, so prices and shell variables are safe.
- Several aligned lines: `\begin{aligned} ... \end{aligned}` inside one `$$` block, with `&` and `\\`.
- Inside a table cell, write `\vert` instead of `|`.
- Never write two opening curly braces in a row (`{{`); put a space between them (`{ {`).

## Footnotes, tables and quotes

```markdown
A claim that needs a note.[^1]

[^1]: The note, listed at the end of the post.

| Part | Load | Result |
| --- | --- | --- |
| Bracket | 2&nbsp;kN | Passes |

> A quotation.
```

## Drafts and preview

Keep unfinished posts in `_drafts/` without a date in the name (`_drafts/short-slug.md`).
Drafts are not built into the site, and `.gitignore` keeps `_drafts/` out of git. The repository is
public, so keep unfinished posts, and anything with unpublished results, out of git until they are ready.

Load the toolchain first (see `README.md`, "Run it locally"), then from the repository root:

```sh
bundle exec jekyll serve --drafts        # drafts included, dated today
bundle exec jekyll serve                 # what GitHub will publish
```

Open <http://127.0.0.1:4000/blog/>. The preview rebuilds when you save a post. Check:

- the post in light and dark themes (moon/sun button) and on a narrow window;
- that math renders and code blocks scroll instead of overflowing;
- every link and image works.

When it is ready, move it to `_posts/` with the date in the name (`_drafts/` is not tracked, so use a
plain `mv`):

```sh
mv _drafts/short-slug.md _posts/YYYY-MM-DD-short-slug.md
```

## Publish

```sh
git status                               # check that only the files you mean to publish are listed
git add _posts/YYYY-MM-DD-short-slug.md assets/posts/short-slug/
git commit -m "Post: short title"
git push
```

GitHub Pages rebuilds in a minute or two; the Actions tab on GitHub shows the build. To fix a published post,
edit it, set `last_modified_at` if the change matters to readers, and push again.

## Where things live

| File | Purpose |
| --- | --- |
| `_posts/` | Published posts |
| `docs/post-template.md` | Template with every front-matter option |
| `_layouts/post.html` | Post page: title block, contents box, body, previous/next links |
| `blog/index.html` | `/blog/`: posts grouped by year, tag links, RSS link |
| `blog/tags.html` | `/blog/tags/`: one section per tag |
| `_includes/latest-posts.html` | "Recent writing" on the home page |
| `_includes/blog/` | Post row, reading time, contents box and figure includes |
| `assets/css/blog.css` | Blog styles (tokens from `main.css`) |
| `assets/js/blog.js` | Copy buttons and heading links on posts |
| `_config.yml`, between `# --- blog ---` and `# --- end blog ---` | Post URLs, reading speed, home count, feed |
