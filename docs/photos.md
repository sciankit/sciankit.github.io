# Adding photos

How to add photos and albums to <https://sciankit.github.io/photos/>.
This folder (`docs/`) is not built into the site, but it is part of the public GitHub repository,
so anyone can read it there.

## Quick start

From the site folder (the one with `_config.yml`):

```bash
~/.local/bin/uv run --with pillow --with ruamel.yaml python scripts/add_photos.py \
    ~/Pictures/atlanta/IMG_2041.jpg \
    --album life-travel \
    --title "Piedmont Park in snow" \
    --caption "Piedmont Park after the first snow of the year." \
    --alt "A snow-covered lawn with bare trees and the Midtown skyline behind them." \
    --location "Atlanta, GA"
```

Then preview (below), commit and push:

```bash
git add assets/photos _data/photos.yml
git commit -m "Add a photo from Piedmont Park"
git push
```

GitHub Pages rebuilds the site in a minute or two. The photo appears in its album on `/photos/` and,
once there are at least 3 photos on the site, in the "Photos" strip at the bottom of the home page.

## What the script does

`scripts/add_photos.py` takes image files, folders, or both. For each image it:

1. Rotates it upright using the camera's EXIF Orientation tag.
2. Converts the colors to sRGB and removes **all** metadata: EXIF, GPS location, camera model,
   XMP, IPTC, ICC profile and comments. It then reopens each output file to check, and stops if
   anything is left.
3. Writes three files into `assets/photos/<album>/`:

   | File | Size | Used for |
   | --- | --- | --- |
   | `<name>.jpg` | Longest side at most 2000px, JPEG quality 82 | No-JS link, fallback |
   | `<name>.webp` | Same size, WebP | Full-screen viewer |
   | `<name>-thumb.jpg` | Just large enough to fill a 600x450 grid cell | Grids on `/photos/` and the home page |

   Images are never upscaled. The output name comes from the file name (`IMG_2041.jpg` becomes
   `img-2041`); use `--name` to choose one. An existing name gets `-2`, `-3` and so on.
4. Appends an entry to `_data/photos.yml`, keeping the comments, blank lines and order already there.

The date is read from the photo's EXIF `DateTimeOriginal`. If there is none (screenshots, edited
exports), it uses `--date`, and failing that the file's modification date. The script prints which
source it used.

Supported inputs: JPEG, PNG (transparency becomes white), WebP, TIFF and BMP. For iPhone HEIC/HEIF
photos, add `--with pillow-heif` to the `uv run` line.

### Options

| Option | Meaning |
| --- | --- |
| `PATH ...` | Image files and/or folders (folders: images directly inside; add `--recursive` for sub-folders) |
| `--album SLUG` | Required. An album `slug` from `_data/photos.yml`: `tools`, `engineering`, `life-travel` |
| `--title "..."` | Optional short label (one line) under the thumbnail in the grid. Without it the grid shows the caption, cut to 3 lines |
| `--caption "..."` | Required. One or two sentences, shown in the full-screen viewer |
| `--alt "..."` | What the image shows, for screen readers. Defaults to the caption |
| `--location "..."` | Place, e.g. `"Atlanta, GA"`. Keep it to a city: never a street address |
| `--date YYYY-MM-DD` | Date to use when the file has no EXIF date |
| `--name NAME` | Output file name (single input only) |
| `--cover` | Show this photo first in its album |
| `--album-title "..."` | Create the album if `--album` does not exist yet |
| `--album-description "..."` | Description for a new album |
| `--quality N` | JPEG quality (default 82) |
| `--dry-run` | Print what would happen; write nothing |
| `--force` | Overwrite files with the same output name |
| `--site DIR` | Site folder, if you run the script from somewhere else |

`--title`, `--caption`, `--alt` and `--location` apply to every input in one run. For a folder of
different photos, either run the script once per photo, or run it once and then edit each entry's
`title`, `caption` and `alt` in `_data/photos.yml`. The script refuses to run (except with `--dry-run`)
when the caption or alt text is missing, shorter than 8 characters, or a placeholder such as `"..."`.

### Dependencies

Nothing to install by hand. `uv run --with pillow --with ruamel.yaml` fetches
[Pillow](https://pillow.readthedocs.io/) (image processing) and
[ruamel.yaml](https://yaml.dev/doc/ruamel.yaml/) (edits YAML without losing comments) into a cached,
throwaway environment. `pillow-heif` is only needed for HEIC files. The script is in `scripts/`,
which is excluded from the build.

## Albums

Albums are listed under `albums:` in `_data/photos.yml`, in the order they appear on the page:

```yaml
albums:
  - slug: life-travel            # lower-case letters, digits and hyphens; used in /photos/#life-travel
    title: "Life & travel"
    description: "Conferences, trips and life outside the lab."
    location: ""                 # optional place for the album's meta line
    cover: ""                    # optional: `file` of the photo to show first
```

To add an album, either add an entry like this by hand, or let the script create it with your first
photo:

```bash
~/.local/bin/uv run --with pillow --with ruamel.yaml python scripts/add_photos.py \
    ~/Pictures/acs-spring/poster.jpg --album conferences --album-title "Conferences" \
    --album-description "Posters, talks and the cities around them." \
    --title "Poster session, ACS Spring 2026" \
    --caption "Presenting my poster at ACS Spring 2026 in Atlanta." \
    --alt "Ankit standing next to a research poster in a conference hall." \
    --location "Atlanta, GA"
```

An album with no photos is left off the page entirely (no filter chip, no section) until its first
photo is added, so it is safe to keep empty albums in `_data/photos.yml`. The filter chips appear
only when at least two albums have photos. To rename an album, change `title`; changing `slug` also
means changing `album:` on its photos and moving its folder.

## Adding a photo by hand

You can also write the entry yourself. Put the files in `assets/photos/<album>/` (resized and with
metadata removed: the script is the easy way to do that), then add:

```yaml
photos:
  - file: "/assets/photos/life-travel/piedmont-snow.jpg"        # full size, longest side <= 2000px
    webp: "/assets/photos/life-travel/piedmont-snow.webp"       # optional; the viewer uses `file` without it
    thumb: "/assets/photos/life-travel/piedmont-snow-thumb.jpg" # optional; grids use `file` without it
    width: 2000                      # pixel size of `file` (prevents layout shift)
    height: 1333
    title: "Piedmont Park in snow"   # optional one-line grid label
    alt: "A snow-covered lawn with bare trees and the Midtown skyline behind them."
    caption: "Piedmont Park after the first snow of the year."
    album: "life-travel"             # an album slug
    date: "2026-01-18"               # YYYY-MM-DD; pages sort newest first
    location: "Atlanta, GA"          # optional, or ""
    position: "50% 30%"              # optional: which part of the photo stays in the 4:3 grid crop
```

Paths start with `/assets/...` and have no site prefix; the templates add it. A photo whose `album`
is not listed under `albums:` is not shown anywhere.

## How the pages use the data

- **`/photos/`** (`photos/index.html`): album chips (All plus each album that has photos, with counts;
  shown only when two or more albums have photos), then one section per non-empty album with a 4:3 grid
  of thumbnails, newest first (the album `cover`, if set, comes first). Two columns on phones. Each
  thumbnail shows its `title` (or the caption, cut to 3 lines). Choosing a chip filters the page and
  puts the album in the URL, e.g. `/photos/#tools`, so the link can be shared. Selecting a thumbnail
  opens a full-screen viewer with Previous/Next buttons, a counter, the full caption and date. Keys: Esc closes, Left/Right move, Home/End jump; on a phone, swipe left or
  right. Without JavaScript, every album is shown and each thumbnail links to its full-size JPEG.
- **Home page** (`_includes/photo-strip.html`): the newest 6 photos (or 3 when there are 3 to 5), each
  linking to `/photos/`. Hidden while the site has fewer than 3 photos.

Files: `photos/index.html`, `_includes/gallery/` (item, lightbox, empty state),
`_includes/photo-strip.html`, `assets/css/gallery.css`, `assets/js/gallery.js`.

## What not to post

The site is public and permanent.

- No photos of other people without their permission. No children, badges, ID cards or screens with
  private information.
- No figures or results from unpublished manuscripts (including slides and posters of them).
- Locations to the city only. The script removes GPS data from the files, but check what is visible
  in the picture itself (house numbers, street signs, boarding passes).
- Only your own photos and screenshots: no stock or AI-generated images.

## Preview locally

From the repository root (setup is in `README.md`):

```bash
bundle exec jekyll serve
```

Open <http://127.0.0.1:4000/photos/>. Check that the photo is upright, the crop in the grid looks
right (use `position` if not), the caption reads well, and the viewer opens it.

## Checklist

- [ ] Alt text says what is in the image; the caption says why it is interesting.
- [ ] Date and location are right (city only).
- [ ] Nothing private in the frame.
- [ ] `assets/photos/<album>/` has the `.jpg`, `.webp` and `-thumb.jpg`, and each is small
      (thumbnails are usually 10 to 80 KB; full JPEGs under about 600 KB).
- [ ] `git status` to check the file list, then `git add assets/photos _data/photos.yml`, commit, push.
