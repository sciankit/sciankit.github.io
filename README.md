# sciankit.github.io

Source for Ankit Bansal's personal site: <https://sciankit.github.io>.
It has a home page, Research, Publications, Projects, a blog, photo albums and a web CV.

GitHub Pages builds it with Jekyll (the `github-pages` gem, Jekyll 3.10). There is no build step of our own:
no npm, no Sass, no GitHub Actions. Push to `main` and GitHub rebuilds the site.

## Folder layout

| Path | What it holds |
|---|---|
| `_config.yml` | Site settings: title, URL, nav menu, plugins, blog settings |
| `_data/` | All page content as YAML (profile, news, research, projects, publications, patents, experience, education, skills, awards, photos). Field reference: `_data/README.md` |
| `index.html` | Home page |
| `research.html`, `publications.html`, `projects.html`, `cv.html`, `404.html` | Section pages, built from `_data/` |
| `blog/`, `_posts/` | Blog index and posts |
| `photos/`, `assets/photos/` | Photo albums and image files |
| `_layouts/`, `_includes/` | Page templates |
| `assets/css/` | `main.css` (design system), then `pages.css`, `blog.css`, `gallery.css` |
| `assets/js/main.js` | Theme toggle |
| `assets/img/` | Favicons, social card (`og.jpg`) |
| `assets/cv/Ankit_Bansal_CV.pdf` | Public CV (no phone, GPA or references) |
| `DESIGN.md` | Design tokens, CSS components and file ownership |
| `docs/` | How-to guides for posts and photos, and the post template |
| `scripts/add_photos.py` | Resizes photos, strips their metadata and adds them to `_data/photos.yml` |

`README.md`, `DESIGN.md`, `docs/` and `scripts/` are not built into the site, but the repository is public,
so anyone can read them on GitHub. Keep private notes out of the repository.

## Install the toolchain once

The preview needs Ruby 3.3 with the same gems GitHub Pages uses (github-pages 232, Jekyll 3.10.0). Two ways
to get them:

- **micromamba (no Homebrew, no sudo; this is what was tested).** It installs Ruby and a C compiler for the
  native gems into `~/.local/share/jekyll-env`:

  ```sh
  # micromamba itself: https://mamba.readthedocs.io/en/latest/installation/micromamba-installation.html
  export MAMBA_ROOT_PREFIX="$HOME/.local/share/micromamba"
  micromamba create -y -p "$HOME/.local/share/jekyll-env" -c conda-forge "ruby=3.3" c-compiler cxx-compiler make pkg-config
  export GEM_HOME="$HOME/.local/share/jekyll-env/share/rubygems/"
  export PATH="$HOME/.local/share/jekyll-env/share/rubygems/bin:$HOME/.local/share/jekyll-env/bin:$PATH"
  gem install --no-document bundler webrick
  gem install --no-document github-pages -v 232
  gem install --no-document html-proofer -v 5.2.3     # optional, for the link check
  ```

  On macOS the compiler uses the Xcode Command Line Tools SDK (`xcode-select --install` if it is missing).

- **Homebrew.** `brew install ruby@3.3` and put its `bin` folder first on your `PATH`, as `brew` explains.
  Then run `bundle install` in the repository (step 2 below). In step 1, skip the `GEM_HOME` and `PATH`
  lines and keep the `LANG` line.

## Run it locally

Run these commands in zsh or bash, from the repository root (your clone of `sciankit.github.io`, the folder
with `_config.yml`).

1. Load the toolchain in your shell (once per terminal; micromamba install):

   ```sh
   export GEM_HOME="$HOME/.local/share/jekyll-env/share/rubygems/"
   export PATH="$HOME/.local/share/jekyll-env/share/rubygems/bin:$HOME/.local/share/jekyll-env/bin:$PATH"
   export LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8
   ```

2. One-time setup in the repository root (writes `Gemfile.lock`, which git ignores):

   ```sh
   bundle install
   ```

3. Live preview with auto-rebuild at <http://127.0.0.1:4000>:

   ```sh
   bundle exec jekyll serve
   ```

   Stop it with Ctrl+C. Changes to `_config.yml` need a restart.

4. Production build, exactly as GitHub builds it (run from the repository root; the output folder must be
   outside it):

   ```sh
   JEKYLL_ENV=production bundle exec jekyll build -d /tmp/sciankit-site
   python3 -m http.server 4100 --bind 127.0.0.1 --directory /tmp/sciankit-site
   ```

   Then open <http://127.0.0.1:4100>. Always build from the repository root: Jekyll only applies the GitHub
   Pages settings when `./Gemfile` is in the current directory.

5. Optional link check (html-proofer is installed in the same toolchain):

   ```sh
   htmlproofer /tmp/sciankit-site --checks 'Links,Images,Scripts' --root-dir /tmp/sciankit-site \
     --swap-urls '^https\://sciankit\.github\.io/:/' --disable-external
   ```

The build prints "To use retry middleware with Faraday v2.0+, install faraday-retry gem". It is harmless; do
not add gems for it.

## Edit content

Almost everything you will want to change is in `_data/`. Each file is plain YAML in display order (newest first);
`_data/README.md` documents every field.

| To change | Edit |
|---|---|
| Name, role, tagline, email, links, research interests | `_data/profile.yml` |
| PhD advisors (Research page) | `advisors` in `_data/profile.yml` |
| Advisors on the CV page | `advisors` on each degree in `_data/education.yml` |
| Home-page news | `_data/news.yml` (the home page shows up to 6 items from the last 12 months; the rest go under "Older news") |
| Research themes (and the two research cards on the home page: `featured: true`) | `_data/research.yml` |
| Projects (and which appear on the home page: `featured: true`) | `_data/projects.yml` |
| Manuscripts, papers, talks, posters | `_data/publications.yml` |
| Patents | `_data/patents.yml` |
| Experience, education, skills, awards | `_data/experience.yml`, `education.yml`, `skills.yml`, `awards.yml` |
| Nav menu | `nav:` in `_config.yml` |
| Home-page intro sentence, "What I work on" and "Background" text | front matter at the top of `index.html` |
| Research-page intro | `intro` in the front matter of `research.html` (the advisor names come from `profile.yml`) |
| Meta description, link previews and the feed summary | `description` in `_config.yml` (pages set their own `description`) |

Rules worth keeping, since the site is public:

- Write dates as `date: "2026-10"` plus `date_label: "Oct 2026"` (Jekyll cannot format `"YYYY-MM"` itself).
- No private contact details (phone, street address), grades, reference contacts, or personal or
  administrative status.
- For unpublished manuscripts, describe results in words only: no numbers, PDFs or figures.

## Add a blog post or photos

- Posts: see [docs/blog.md](docs/blog.md). In short, add `_posts/YYYY-MM-DD-title.md` with front matter;
  it appears at `/blog/YYYY/title/` and in the RSS feed (`/feed.xml`).
- Photos: see [docs/photos.md](docs/photos.md). Resize and strip location data (EXIF/GPS) before committing.

## Update the CV PDF

The public CV is built from a LaTeX source kept outside this repository (the `cv_web` folder next to your
other CV versions), with [Tectonic](https://tectonic-typesetting.github.io/):

```sh
cd <your CV folder>/cv_web
tectonic main.tex
cp main.pdf <path to your clone of sciankit.github.io>/assets/cv/Ankit_Bansal_CV.pdf
```

Before you copy it, open the PDF and check that it has no phone number, GPA, references or numbers from
unpublished work. Then update `cv.updated`, `cv.updated_label` and `cv.pages` in `_data/profile.yml`.

## Publish on GitHub Pages

The site is a GitHub Pages **user site**, so the repository must be named exactly `sciankit.github.io`
(owner `sciankit`, public).

First time, from the site folder:

```sh
grep -rnE '/User[s]/|/home/[a-z]' . --exclude-dir=.git --exclude-dir=.jekyll-cache --exclude-dir=_site
                                                    # must print nothing: no local paths in public files
git init -b main
git status                                          # review the list: no drafts, notes or private files
git add -A
git commit -m "First version of the site"
gh repo create sciankit/sciankit.github.io --public --source=. --remote=origin --push
```

Then on GitHub: **Settings → Pages → Build and deployment → Source: Deploy from a branch**, branch `main`,
folder `/ (root)`. The first build takes a minute or two; the **Actions** tab shows its progress.
The site appears at <https://sciankit.github.io>.

After that, every push to `main` republishes. Look at `git status` before you add files:

```sh
git status
git add -A && git commit -m "Describe the change" && git push
```

Notes:

- Do not add a `.nojekyll` file; GitHub must run Jekyll.
- `_site/`, `.jekyll-cache/`, `Gemfile.lock`, `_drafts/` and `.DS_Store` are in `.gitignore`.
- The repository is public. Everything you commit can be read on GitHub, including files Jekyll does not
  build (`docs/`, `DESIGN.md`, a future-dated post). Keep drafts and anything with unpublished results out
  of git.
- Files over 100 MB are rejected by GitHub, and Pages sites have a 1 GB soft limit. Keep photos resized.
- GitHub builds in UTC; `timezone: America/New_York` in `_config.yml` keeps post dates stable. Posts dated in
  the future are not built into the site until that date (after the next build), but the file is public on
  GitHub as soon as it is pushed.
