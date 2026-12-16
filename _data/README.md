# Site data (`_data/`)

Content for every page lives here, taken from Ankit's CV (Oct 2026), his one-page resume and the StressLoop README. Page builders should not need the CV. Jekyll ignores this README; it only reads `.yml`, `.yaml`, `.json`, `.csv` and `.tsv` files in `_data`.

## Rules for page builders

- **Paths.** Site paths here (`/assets/...`) carry no baseurl. Always write `{{ site.data.profile.cv.pdf | relative_url }}`. External URLs are complete `https://` links and are used as they are.
- **Dates.** `date`, `start` and `end` are `"YYYY-MM"` strings, for sorting only. Jekyll's `date` filter **cannot parse** `"YYYY-MM"` (Ruby's `Time.parse` raises), so show the matching display field: `date_label` ("Oct 2026") or `period` ("Aug 2024 – present"). `end` may be `"present"`.
- **Order.** Every list is already in display order (newest first, or the order noted at the top of the file). No sorting is needed.
- **Markdown.** Some text fields allow simple inline markdown (`*italic*` for journal names). Render those with `| markdownify | remove: '<p>' | remove: '</p>' | strip`. Every other field is plain text; escape it with `| escape`. No field contains HTML.
- **Unicode.** Text uses real characters: `–` (en dash, for ranges), `₂`, `₀`, `γ`, `è`. Files are UTF-8.
- **Empty values.** Optional strings are `""` and optional lists are `[]`, so `{% if x != "" %}` / `{% if x.size > 0 %}` both work. An empty `year:` is `nil`.
- **Cross-references.** Entries carry an `id` or `slug`. Other files point at them with fields such as `project:`, `publication:`, `patent:` and `outputs:`. Look them up with `where`, e.g. `{% assign p = site.data.projects | where: "slug", item.project | first %}`.
- **Public-content limits** (the site and this repository are public): no private contact details (phone, street address), grades, reference contacts, or personal or administrative status. Unpublished manuscripts are described in words only: no numeric results, PDFs or figures. Do not add links that are not in these files (no Google Scholar, ORCID or Devpost profile; the IJMER paper has no link; StressLoop has no code link yet).

## profile.yml (map)

The longer first-person text lives with the page that shows it: the home intro in `index.html` front matter,
the Research intro in `research.html` front matter. The meta description, `og:description` and the feed summary
come from `description` in `_config.yml` (each page can set its own `description`).

| Field | Type | Notes |
| --- | --- | --- |
| `name` | string | "Ankit Bansal" |
| `role` | string | One-line role, e.g. under the name |
| `affiliation`, `affiliation_short` | string | "Georgia Institute of Technology" / "Georgia Tech" |
| `location` | string | "Atlanta, GA" (never more precise) |
| `email` | string | Use as `mailto:` |
| `links.github`, `links.linkedin` | URL | Profile links |
| `links.github_label`, `links.linkedin_label` | string | Short visible text for those links |
| `tagline` | string | One first-person sentence for the home hero |
| `research_interests` | list of strings | Short phrases (Research page sidebar) |
| `advisors` | list of `{name}` | PhD advisors. The Research page renders "advised by ..." from this list; the CV page uses `education.yml` |
| `cv.pdf` | path | Public 4-page CV PDF |
| `cv.updated`, `cv.updated_label`, `cv.pages` | string, string, int | "2026-10", "Oct 2026", 4 |

## news.yml (list, newest first, 14 items)

The home page shows up to 6 items from the last 12 months (by `date`, against the build date) and puts every
other item under "Older news".

| Field | Type | Notes |
| --- | --- | --- |
| `date` | "YYYY-MM" | Sorting only |
| `date_label` | string | "Oct 2026": show this |
| `type` | string | One of `award`, `talk`, `poster`, `patent`, `hackathon`, `project`, `paper`, `milestone` (for an icon or label) |
| `text` | string | One sentence, first person; inline markdown allowed |
| `link`, `link_label` | URL or site path, string | Optional link and its visible text. Full `https://` URLs are external; a site path (`/blog/...`) goes through `relative_url` |
| `project` | slug | Optional, points to `projects.yml`; links to `/projects/#slug` when there is no `link` |
| `publication` | id | Optional, points to an `id` in `publications.yml` (manuscripts or presentations); links to `/publications/#id` when there is no `link` or `project` |
| `patent` | string | Optional patent number, points to `patents.yml` `patent_number`; links to `/publications/#patent-<number>` as the last fallback |

## research.yml (list, current work first, 4 themes)

| Field | Type | Notes |
| --- | --- | --- |
| `slug` | string | Anchor id, e.g. `#gc-qeq` |
| `title` | string | Theme title |
| `period` | string | "2024 – present" |
| `start` | "YYYY-MM" | Sorting only |
| `where` | string | Institution |
| `summary` | string | 2–4 first-person sentences; inline markdown allowed |
| `methods` | list of strings | Methods, tools and topics, for chips |
| `outputs` | list of `{id, title}` | Each `id` is a manuscript or presentation in `publications.yml`; `title` is its exact title |
| `featured` | bool | Optional. `true` puts the theme in the home "Selected work" grid (now `gc-qeq` and `constant-potential-dft`) |
| `card_title`, `one_line`, `card_note` | string | Home card: title (defaults to `title`), one sentence, and a short muted status line. No numbers from unpublished work |

## projects.yml (list)

Order: `ai`, then `engineering`, then `course`; newest first within each. 17 projects, 2 featured.

| Field | Type | Notes |
| --- | --- | --- |
| `slug` | string | Unique; use for anchors or URLs |
| `title` | string | Project name |
| `one_line` | string | Card subtitle, one sentence |
| `period` | string | Display date: "Oct 2026", "Sep 2021 – Jul 2024", "Fall 2025" |
| `start` | "YYYY-MM" | Sorting only |
| `category` | string | `ai`, `engineering` or `course` (filter or section key) |
| `context` | string | `personal`, `hackathon`, `team`, `industry`, `research` or `course` |
| `event` | string | Hackathon or course name, or `""` |
| `org` | string | Company or team, or `""` |
| `team` | string | Team description (e.g. "Team of 3"), or `""` when unknown or solo. Name teammates only when the CV does |
| `description` | string | 2–4 sentences; inline markdown allowed |
| `highlights` | list of strings | Optional extra bullets for a detail view (StressLoop only so far) |
| `awards` | list of strings | Awards this project won, or `[]` |
| `tags` | list of strings | Chips |
| `links` | list of `{label, url}` | External links, or `[]` |
| `note` | string | Short status note, e.g. "Code is not public yet.", or `""` |
| `related_patents` | list of strings | Patent numbers in `patents.yml` |
| `related_publications` | list of ids | Ids in `publications.yml` |
| `featured` | bool | `true` for the home-page grid, which pairs 2 research themes with 2 agent projects: stressloop and paper2structure. Leave it out or set `false` for the rest (the Projects page treats a missing value as `false`) |
| `image`, `image_width`, `image_height`, `image_alt` | path, int, int, string | Optional 16:9 picture (1200 x 675), shown on the Projects page (not on the home cards, which stay text-only so the 2 x 2 grid is even). Only public images; never figures from unpublished work. `image` is a site path (pass through `relative_url`) |

## publications.yml (map)

Top-level keys: `self`, `manuscripts`, `earlier_papers`, `presentations`, `schools`.

`self` is `"A. Bansal"`. Bold the author string that equals it:

```liquid
{% for a in pub.authors %}{% if a == site.data.publications.self %}<strong>{{ a }}</strong>{% else %}{{ a }}{% endif %}{% unless forloop.last %}, {% endunless %}{% endfor %}
```

`manuscripts` and `earlier_papers` entries:

| Field | Type | Notes |
| --- | --- | --- |
| `id` | string | Referenced from news, research and projects |
| `authors` | list of strings | In order, as on the CV |
| `first_author` | bool | Ankit is first author |
| `title` | string | Exact title (Unicode subscripts) |
| `venue`, `venue_short` | string | Journal; `""` while in preparation. Italicize when shown |
| `status` | string | "Revision submitted", "Accepted", "Under review", "In preparation" or "Published" |
| `year` | int or nil | nil for manuscripts in preparation |
| `note` | string | e.g. "Submitted Jul 2026", or `""` |
| `research` / `project` | string | Related research slug or project slug |

`presentations` (newest first):

| Field | Type | Notes |
| --- | --- | --- |
| `id` | string | |
| `type` | string | "Poster", "Talk", "Talk and poster" or "Team presentation" |
| `title` | string | Exact title; team presentations use "Avishkar Hyperloop team presentation" |
| `event`, `location` | string | `location` may be `""` |
| `date`, `date_label` | "YYYY-MM", string | |
| `award` | string | e.g. "Best Poster Award"; `""` if none. Highlight when set |
| `research` / `project` | string | Related research slug or project slug |

`schools`: `id`, `title`, `location`, `date`, `date_label`.

## patents.yml (list, 7 granted Indian patents, oldest application first)

| Field | Type | Notes |
| --- | --- | --- |
| `title` | string | Patent title |
| `application` | string | Indian application number |
| `patent_number` | string | Granted patent number |
| `status` | string | All "Granted" |
| `filed_year`, `filed_date` | int, "YYYY-MM-DD" | Filing date |
| `granted_date` | "YYYY-MM-DD" or `""` | Known for 566261, 578216 and 587506 only |
| `pct` | string | PCT publication number, or `""` |
| `context` | string | Where the work was done |
| `project` | slug | Related project in `projects.yml` |
| `summary` | string | One plain sentence on what it does |

No patent links: none are in the sources.

## experience.yml (map of three lists)

Keys: `research`, `industry`, `leadership` (engineering teams). Each entry:

| Field | Type | Notes |
| --- | --- | --- |
| `title` | string | Role (may include year ranges for role changes) |
| `org`, `location` | string | |
| `start`, `end` | "YYYY-MM" | `end` may be "present" |
| `period` | string | Display string |
| `bullets` | list of strings | 1–3 items; inline markdown allowed |

## education.yml (list, newest first)

| Field | Type | Notes |
| --- | --- | --- |
| `degree`, `field` | string | "Ph.D.", "Computational Science and Engineering" |
| `institution`, `institution_short`, `location` | string | |
| `start`, `end`, `period` | | As in experience.yml |
| `research_label`, `research` | string | Label ("Research", "Thesis" or "Project") and its text |
| `advisors` | list of strings | May be `[]` |
| `notes` | list of strings | May be `[]` |
| `coursework` | list of strings | May be `[]` |

No GPA by design.

## skills.yml (list of groups, in display order)

Each group: `group` (string) and `items` (list of strings).

## awards.yml (list, newest first)

| Field | Type | Notes |
| --- | --- | --- |
| `year` | int or nil | nil when the source gives no year (HRI fellowship) |
| `year_label` | string | Optional; shown in the date column when `year` is empty (e.g. "M.S."). Undated items are listed last |
| `title` | string | The award or result |
| `event` | string | Event or awarding body |
| `detail` | string | What it was for, or `""` |
| `team` | bool | `true` for team results; label them as such |

## Files owned elsewhere

`photos.yml` (photo gallery) is maintained separately and is not described here.
