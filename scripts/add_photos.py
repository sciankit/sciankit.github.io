#!/usr/bin/env python3
"""Add photos to the site: resize, strip metadata, and register them in _data/photos.yml.

Run from the site folder (the one with _config.yml):

    ~/.local/bin/uv run --with pillow --with ruamel.yaml python scripts/add_photos.py \
        PHOTO_OR_FOLDER [MORE ...] --album SLUG --title "Short label" \
        --caption "One or two sentences about the photo." --alt "What the image shows."

--alt and --caption are required (at least 8 characters, no placeholders) unless --dry-run is set.

For each image it:
  1. rotates it upright from the EXIF Orientation tag;
  2. converts it to sRGB and drops all metadata (EXIF, GPS, XMP, IPTC, ICC, comments);
  3. writes three files into assets/photos/<album>/:
       <name>.jpg        longest side at most 2000px, JPEG quality 82 (lightbox and no-JS link)
       <name>.webp       the same image as WebP (the lightbox prefers it)
       <name>-thumb.jpg  thumbnail that fills a 600x450 grid cell
  4. appends an entry to _data/photos.yml, keeping its comments and order.

The date comes from EXIF DateTimeOriginal when present, else --date, else the file's
modification date. Images are never upscaled.

Dependencies: Pillow and ruamel.yaml (both pulled in by the `uv run --with` flags above).
HEIC/HEIF photos from an iPhone also need: --with pillow-heif
Docs: docs/photos.md. Ownership: gallery.
"""
from __future__ import annotations

import argparse
import datetime as dt
import io
import os
import re
import sys
import tempfile
import unicodedata
from pathlib import Path

try:
    from PIL import Image, ImageCms, ImageOps
except ImportError:  # pragma: no cover
    sys.exit("Pillow is missing. Run with: uv run --with pillow --with ruamel.yaml python scripts/add_photos.py ...")

try:
    from ruamel.yaml import YAML
    from ruamel.yaml.comments import CommentedMap, CommentedSeq
    from ruamel.yaml.scalarstring import DoubleQuotedScalarString as Q
except ImportError:  # pragma: no cover
    sys.exit("ruamel.yaml is missing. Run with: uv run --with pillow --with ruamel.yaml python scripts/add_photos.py ...")

try:  # optional: HEIC/HEIF support
    import pillow_heif  # type: ignore

    pillow_heif.register_heif_opener()
    HEIF = True
except ImportError:
    HEIF = False

FULL_MAX = 2000          # longest side of the web JPEG/WebP
THUMB_BOX = (600, 450)   # the thumbnail covers at least this box (one 4:3 grid cell at 2x)
JPEG_QUALITY = 82
WEBP_QUALITY = 80
THUMB_QUALITY = 78
WARN_BYTES = 400 * 1024
MIN_TEXT = 8             # shortest alt text or caption accepted (rejects "..." and other stand-ins)

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp"}
HEIF_EXTS = {".heic", ".heif"}

EXIF_IFD = 0x8769
TAG_DATETIME_ORIGINAL = 0x9003
TAG_DATETIME_DIGITIZED = 0x9004
TAG_DATETIME = 0x0132

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


# --------------------------------------------------------------------------- helpers
def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return text or "photo"


def site_root(arg: str | None) -> Path:
    if arg:
        root = Path(arg).expanduser().resolve()
    else:
        root = Path(__file__).resolve().parent.parent
    if not (root / "_config.yml").is_file():
        sys.exit(f"{root} does not look like the site folder (no _config.yml). Use --site.")
    return root


def collect_inputs(paths: list[str], recursive: bool) -> list[Path]:
    exts = IMAGE_EXTS | (HEIF_EXTS if HEIF else set())
    found: list[Path] = []
    for raw in paths:
        p = Path(raw).expanduser()
        if p.is_dir():
            it = p.rglob("*") if recursive else p.iterdir()
            for f in sorted(it):
                if f.is_file() and f.suffix.lower() in exts and not f.name.startswith("."):
                    found.append(f)
                elif f.is_file() and f.suffix.lower() in HEIF_EXTS and not HEIF:
                    print(f"  skip {f.name}: HEIC needs `--with pillow-heif`", file=sys.stderr)
        elif p.is_file():
            if p.suffix.lower() in HEIF_EXTS and not HEIF:
                sys.exit(f"{p.name} is HEIC/HEIF. Add `--with pillow-heif` to the uv command.")
            found.append(p)
        else:
            sys.exit(f"Not found: {p}")
    if not found:
        sys.exit("No images found.")
    return found


def exif_date(img: Image.Image) -> dt.date | None:
    """DateTimeOriginal (or Digitized, or DateTime) as a date, if the file has one."""
    try:
        exif = img.getexif()
    except Exception:
        return None
    candidates = []
    try:
        sub = exif.get_ifd(EXIF_IFD)
        candidates += [sub.get(TAG_DATETIME_ORIGINAL), sub.get(TAG_DATETIME_DIGITIZED)]
    except Exception:
        pass
    candidates.append(exif.get(TAG_DATETIME))
    for value in candidates:
        if not value:
            continue
        if isinstance(value, bytes):
            value = value.decode("ascii", "ignore")
        m = re.match(r"\s*(\d{4})[:\-](\d{2})[:\-](\d{2})", str(value))
        if m:
            try:
                d = dt.date(int(m[1]), int(m[2]), int(m[3]))
            except ValueError:
                continue
            if d.year > 1900:
                return d
    return None


def to_srgb(img: Image.Image, icc: bytes | None) -> Image.Image:
    """Convert pixels from an embedded ICC profile (e.g. Display P3) to sRGB."""
    if not icc:
        return img
    try:
        src = ImageCms.ImageCmsProfile(io.BytesIO(icc))
        dst = ImageCms.createProfile("sRGB")
        mode = "RGBA" if "A" in img.getbands() else "RGB"
        if img.mode != mode:
            img = img.convert(mode)
        return ImageCms.profileToProfile(img, src, dst, outputMode=mode)
    except Exception as exc:  # unusual profile: keep the pixels as they are
        print(f"  note: could not convert ICC profile ({exc}); using pixels as-is", file=sys.stderr)
        return img


def flatten_rgb(img: Image.Image) -> Image.Image:
    """RGB with transparency composited on white."""
    if img.mode in ("I;16", "I;16B", "I;16L", "I"):
        img = img.point(lambda v: v / 256).convert("L")
    if img.mode == "P":
        img = img.convert("RGBA")
    if img.mode in ("RGBA", "LA"):
        rgba = img.convert("RGBA")
        bg = Image.new("RGB", rgba.size, (255, 255, 255))
        bg.paste(rgba, mask=rgba.getchannel("A"))
        return bg
    return img.convert("RGB")


def bare_copy(img: Image.Image) -> Image.Image:
    """A new image built from pixel data only, so no metadata can ride along."""
    return Image.frombytes("RGB", img.size, img.tobytes())


def fit_long_side(img: Image.Image, max_side: int) -> Image.Image:
    w, h = img.size
    scale = min(1.0, max_side / max(w, h))
    if scale >= 1.0:
        return img
    return img.resize((max(1, round(w * scale)), max(1, round(h * scale))), Image.LANCZOS, reducing_gap=3.0)


def cover_box(img: Image.Image, box: tuple[int, int]) -> Image.Image:
    w, h = img.size
    scale = min(1.0, max(box[0] / w, box[1] / h))
    if scale >= 1.0:
        return img
    return img.resize((max(1, round(w * scale)), max(1, round(h * scale))), Image.LANCZOS, reducing_gap=3.0)


def save_jpeg(img: Image.Image, path: Path, quality: int) -> None:
    img.save(path, "JPEG", quality=quality, optimize=True, progressive=True, subsampling="4:2:0")


def save_webp(img: Image.Image, path: Path, quality: int) -> None:
    img.save(path, "WEBP", quality=quality, method=6)


def has_metadata(path: Path) -> list[str]:
    with Image.open(path) as im:
        found = []
        if len(im.getexif()):
            found.append("EXIF")
        for key in ("icc_profile", "xmp", "XML:com.adobe.xmp", "photoshop", "comment", "exif"):
            if im.info.get(key):
                found.append(key)
        return found


def kb(n: int) -> str:
    return f"{n / 1024:.0f} KB"


# --------------------------------------------------------------------------- YAML
def make_yaml() -> YAML:
    y = YAML()  # round-trip: keeps comments, order and quoting
    y.preserve_quotes = True
    y.indent(mapping=2, sequence=4, offset=2)
    y.width = 4096
    return y


def load_data(path: Path, y: YAML):
    if path.exists():
        with path.open(encoding="utf-8") as fh:
            data = y.load(fh)
    else:
        data = None
    if data is None:
        data = CommentedMap()
    for key in ("albums", "photos"):
        seq = data.get(key)
        if seq is None:
            seq = CommentedSeq()
            data[key] = seq
        if not isinstance(seq, list):
            sys.exit(f"{path}: `{key}` must be a list.")
        if isinstance(seq, CommentedSeq) and seq.fa.flow_style():
            seq.fa.set_block_style()  # `photos: []` becomes a normal block list
    return data


def append_entry(seq, item: CommentedMap) -> None:
    """Append to a YAML list, keeping a blank line or comment that followed the old last item
    after the new last item (ruamel attaches it to the previous item's last key)."""
    prev = seq[-1] if len(seq) else None
    seq.append(item)
    if not isinstance(prev, CommentedMap) or not prev:
        return
    last_key = list(prev.keys())[-1]
    slot = prev.ca.items.get(last_key)
    if slot and len(slot) > 2 and slot[2] is not None:
        item.ca.items[list(item.keys())[-1]] = [None, None, slot[2], None]
        slot[2] = None


def write_yaml_atomic(path: Path, data, y: YAML) -> None:
    buf = io.StringIO()
    y.dump(data, buf)
    text = buf.getvalue()
    fd, tmp = tempfile.mkstemp(prefix=".photos-", suffix=".yml", dir=str(path.parent))
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(text)
    os.replace(tmp, path)


# --------------------------------------------------------------------------- main
def main() -> int:
    ap = argparse.ArgumentParser(
        description="Resize photos, strip their metadata and add them to _data/photos.yml.",
        epilog="Example: uv run --with pillow --with ruamel.yaml python scripts/add_photos.py "
        "~/Pictures/ga-tech/*.jpg --album life-travel --caption \"Tech Tower at dusk.\" "
        "--alt \"Brick tower with a lit TECH sign against a dark blue sky.\" --location \"Atlanta, GA\"",
    )
    ap.add_argument("inputs", nargs="+", metavar="PATH", help="image files and/or folders")
    ap.add_argument("--album", required=True, help="album slug from _data/photos.yml, e.g. tools")
    ap.add_argument("--album-title", help="create the album with this title if it does not exist yet")
    ap.add_argument("--album-description", default="", help="description for a new album")
    ap.add_argument("--title", default="", help="short one-line label under the thumbnail in the grid (optional)")
    ap.add_argument("--caption", default="", help="caption for the full-screen viewer (same for every input)")
    ap.add_argument("--alt", default="", help="alt text: what the image shows (defaults to the caption)")
    ap.add_argument("--location", default="", help='place, e.g. "Atlanta, GA"')
    ap.add_argument("--date", help="YYYY-MM-DD, used when the file has no EXIF date")
    ap.add_argument("--name", help="output file name (single input only); default: from the file name")
    ap.add_argument("--cover", action="store_true", help="make this photo the album cover (shown first)")
    ap.add_argument("--quality", type=int, default=JPEG_QUALITY, help=f"JPEG quality (default {JPEG_QUALITY})")
    ap.add_argument("--recursive", action="store_true", help="look inside sub-folders too")
    ap.add_argument("--site", help="site folder (default: the folder above scripts/)")
    ap.add_argument("--force", action="store_true", help="overwrite existing output files with the same name")
    ap.add_argument("--dry-run", action="store_true", help="show what would happen; write nothing")
    args = ap.parse_args()

    root = site_root(args.site)
    data_path = root / "_data" / "photos.yml"
    y = make_yaml()
    data = load_data(data_path, y)
    albums = data["albums"]
    photos = data["photos"]

    slug = args.album.strip()
    if not SLUG_RE.match(slug):
        sys.exit(f"Album slug {slug!r} must be lower-case letters, digits and hyphens, e.g. life-travel.")
    album = next((a for a in albums if a.get("slug") == slug), None)
    if album is None:
        if not args.album_title:
            known = ", ".join(str(a.get("slug")) for a in albums) or "(none yet)"
            sys.exit(f"No album {slug!r} in {data_path.name}. Known albums: {known}.\n"
                     f"To create it, add --album-title \"Title\" (and optionally --album-description).")
        album = CommentedMap()
        album["slug"] = slug
        album["title"] = Q(args.album_title)
        album["description"] = Q(args.album_description)
        album["location"] = Q("")
        album["cover"] = Q("")
        append_entry(albums, album)
        print(f"New album: {slug} ({args.album_title})")

    if args.date:
        try:
            fallback_date = dt.date.fromisoformat(args.date)
        except ValueError:
            sys.exit("--date must look like 2026-10-31")
    else:
        fallback_date = None

    inputs = collect_inputs(args.inputs, args.recursive)
    if args.name and len(inputs) > 1:
        sys.exit("--name only works with a single input file.")

    title = args.title.strip()
    caption = args.caption.strip()
    alt = (args.alt or args.caption).strip()

    def placeholder(text: str) -> bool:
        # Empty, "...", "TODO" and other stand-ins: the site is public, so refuse them.
        t = text.strip().strip(".").strip()
        return len(text.strip()) < MIN_TEXT or not t or t.lower() in {"todo", "tbd", "caption", "alt", "xxx"}

    problems = []
    if placeholder(alt):
        problems.append("--alt (or --caption) must say what the image shows, in a full sentence")
    if placeholder(caption):
        problems.append("--caption must be a real sentence about the photo")
    if problems:
        message = "; ".join(problems) + f" (at least {MIN_TEXT} characters, not a placeholder such as \"...\")."
        if args.dry_run:
            print(f"warning: {message}", file=sys.stderr)
        else:
            sys.exit(f"error: {message}\nThe site is public; write the text now, or use --dry-run to test.")

    out_dir = root / "assets" / "photos" / slug
    taken = {str(p.get("file")) for p in photos} | {str(p.get("thumb")) for p in photos}
    added = []

    for src in inputs:
        base = slugify(args.name or src.stem)
        name, n = base, 2
        while not args.force and (
            (out_dir / f"{name}.jpg").exists()
            or f"/assets/photos/{slug}/{name}.jpg" in taken
            or any(a["name"] == name for a in added)
        ):
            name, n = f"{base}-{n}", n + 1

        with Image.open(src) as im:
            im.load()
            date = exif_date(im)
            date_src = "EXIF"
            if date is None:
                if fallback_date:
                    date, date_src = fallback_date, "--date"
                else:
                    date = dt.date.fromtimestamp(src.stat().st_mtime)
                    date_src = "file date (no EXIF date; pass --date to set it)"
            icc = im.info.get("icc_profile")
            upright = ImageOps.exif_transpose(im)
            upright = to_srgb(upright, icc)
            clean = bare_copy(flatten_rgb(upright))

        full = fit_long_side(clean, FULL_MAX)
        thumb = cover_box(full, THUMB_BOX)
        w, h = full.size

        jpg = out_dir / f"{name}.jpg"
        webp = out_dir / f"{name}.webp"
        th = out_dir / f"{name}-thumb.jpg"
        site = f"/assets/photos/{slug}"

        entry = CommentedMap()
        entry["file"] = Q(f"{site}/{name}.jpg")
        entry["webp"] = Q(f"{site}/{name}.webp")
        entry["thumb"] = Q(f"{site}/{name}-thumb.jpg")
        entry["width"] = w
        entry["height"] = h
        if title:
            entry["title"] = Q(title)
        entry["alt"] = Q(alt)
        entry["caption"] = Q(caption)
        entry["album"] = Q(slug)
        entry["date"] = Q(date.isoformat())
        entry["location"] = Q(args.location.strip())

        print(f"{src.name} -> {site}/{name}.jpg  {clean.size[0]}x{clean.size[1]} -> {w}x{h}, "
              f"thumb {thumb.size[0]}x{thumb.size[1]}, date {date.isoformat()} ({date_src})")

        if not args.dry_run:
            out_dir.mkdir(parents=True, exist_ok=True)
            save_jpeg(full, jpg, args.quality)
            save_webp(full, webp, WEBP_QUALITY)
            save_jpeg(thumb, th, THUMB_QUALITY)
            sizes = [jpg.stat().st_size, webp.stat().st_size, th.stat().st_size]
            left = sorted({m for f in (jpg, webp, th) for m in has_metadata(f)})
            print(f"   wrote jpg {kb(sizes[0])}, webp {kb(sizes[1])}, thumb {kb(sizes[2])}; "
                  f"metadata left: {', '.join(left) if left else 'none'}")
            if left:
                print("   error: metadata survived; not adding this photo", file=sys.stderr)
                return 1
            if sizes[0] > WARN_BYTES:
                print(f"   note: the JPEG is over {kb(WARN_BYTES)}; the lightbox loads the WebP "
                      f"({kb(sizes[1])}). Lower --quality if you want it smaller.")

        append_entry(photos, entry)
        added.append({"name": name, "entry": entry})

    if args.cover and added and album is not None:
        album["cover"] = Q(str(added[0]["entry"]["file"]))
        print(f"Album cover: {album['cover']}")

    if args.dry_run:
        print("\n--dry-run: nothing written. These entries would be appended to photos:")
        preview = CommentedSeq([a["entry"] for a in added])
        y.dump(preview, sys.stdout)
        return 0

    write_yaml_atomic(data_path, data, y)
    print(f"\nAdded {len(added)} photo(s) to {data_path.relative_to(root)} (album: {slug}).")
    print("Preview: bundle exec jekyll serve, then open /photos/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
