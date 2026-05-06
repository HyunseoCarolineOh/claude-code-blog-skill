---
name: blog
description: |
  Bilingual (Korean + English) blog publishing skill that writes a post to a Supabase `blog_posts` table.
  Six fixed categories (`build-log` / `tech` / `til` / `biz` / `essay` / `scrap`), 5-pattern title rules,
  body card images and ribbon covers auto-generated, hybrid storage (MCP SQL for reads, Python REST for body and images).
disable-model-invocation: true
argument-hint: "[topic] | from-git | edit <id-or-slug>"
---

# Blog Post Skill

## Configuration

The skill reads Supabase credentials from environment variables. Set these before use:

- `SUPABASE_PROJECT_ID` — your Supabase project ref
- `SUPABASE_ANON_KEY` — the anon (public) API key, protected by RLS policies
- `BLOG_TABLE` (optional, default: `blog_posts`)
- `STORAGE_BUCKET` (optional, default: `blog-images`)

The MCP server name follows your Supabase MCP installation, e.g. `mcp__supabase__execute_sql`.

- **Categories** (DB CHECK): `build-log` / `tech` / `til` / `biz` / `essay` / `scrap`
  - `scrap` is reserved for curating external links — the `/blog` writer flow excludes it
- **Status** (DB CHECK): `draft` / `scheduled` / `published`

## Storage strategy (hybrid)

| Operation | Tool |
|---|---|
| Slug duplication check, edit-mode SELECT | MCP `mcp__supabase__execute_sql` |
| Body INSERT/UPDATE | Python REST → `scripts/save_post.py` |
| Image Storage upload | Python REST → `scripts/save_post.py` (same script) |
| Publish/schedule status change | MCP `mcp__supabase__execute_sql` |

**Never INSERT body content via SQL** — quotes, backticks, and dollar signs collide with markdown. Always use the Python REST path.

---

## Workflow overview

1. Parse arguments → determine mode
2. Gather context
3. Title candidates (3) + outline (`reference/title-rules.md`)
4. Korean body (`reference/tone-library.md`)
5. Excerpt candidates (2) (`reference/excerpt-rules.md`)
6. English translation
7. SEO metadata
8. Body images (category-branched — `scripts/render_cards.py`)
9. Cover image (`scripts/render_cover.py`)
10. Storage upload + DB save (`scripts/save_post.py`)
11. Publish/schedule options

---

## Step 1: Argument parsing

Inspect `$ARGUMENTS`:

| Input | Mode |
|---|---|
| (empty) | **Conversational** — interactive question batch |
| `from-git` | **Git** — scan `git log` / `git diff` for material |
| `edit <id-or-slug>` | **Edit** — modify existing post |
| First word is a category (`build-log`/`tech`/`til`/`biz`/`essay`) | **Category + Topic** |
| Otherwise | **Topic** (default category: `essay`) |

Report the detected mode in one line: "Detected: {mode}, proceeding."

## Step 2: Context gathering

**2-A. Conversational** — five questions in a single message:
1. Topic draft
2. Category
3. Target reader
4. Core message in one line
5. Current stage / background context (optional)

**2-B. Git mode (`from-git`)**:
- `git log --oneline -20`, `git diff --stat HEAD~10`
- Read `README.md` / `CLAUDE.md` if present
- Ask: "Anything here worth a blog post? What angle?"

**2-C. Topic mode**:
- Acknowledge the topic, then 2–3 follow-ups:
  1. What can the reader learn most?
  2. Any specific personal episode?
  3. (tech category) Need code or diagrams?

**2-D. Edit mode (`edit <value>`)** — query existing post via MCP:

```sql
SELECT id, title, slug, content, excerpt, category, tags, status, translations, featured_image_url
FROM blog_posts WHERE id::text = '<value>' OR slug = '<value>';
```

Show summary, ask: "Which parts to revise? (body expansion, tone change, structural rework, English refresh, etc.)"

Variables collected:
```
TITLE_DRAFT, CATEGORY, AUDIENCE, KEY_MESSAGE, CONTEXT
SLUG_DRAFT  = lowercase-hyphenated English slug (no Korean)
IMG_SEED    = int(md5(SLUG_DRAFT).hexdigest(), 16) % 100
```

## Step 3: Title candidates + outline

Read `reference/title-rules.md` and apply the 5 patterns (question / outcome / colon / reversal / series).

Present 3 candidates from different patterns:

```
[Title candidates — 5 patterns]

A (question):  ...
B (outcome):   ...
C (colon):     ...

A/B/C or your own (Enter = A):
```

After confirmation, update `TITLE` and recompute `SLUG`.

Then the outline:

```
## Outline
Category: {CATEGORY}
Tags: [tag1, tag2, tag3]

### Structure
1. Intro — [hook / problem]
2. Body 1 — [key content]
3. Body 2 — [examples / code / analysis]
4. Closing — [insight / next steps]

Estimated length: ~{N} characters
Image policy: {body cards + cover auto / cover only / user-confirmed}
```

Image policy (auto-decided):
- `build-log` / `tech` → body cards + cover, automatic
- `til` / `essay` → cover only
- `biz` → ask user

Wait for user approval.

## Step 4: Korean body

Read `reference/tone-library.md`:
- If user mentions "D2 tone", "operations style" → `tone: d2-operations`
- Otherwise → category-specific guide

Writing rules:
- Markdown only (no raw HTML — editor uses ReactMarkdown + remarkGfm)
- Mix Korean with English technical terms naturally
- Mark image positions as `![{description}](IMAGE_PLACEHOLDER_N)` (replaced with real URLs in Steps 8/10)
- **Apply the blog glossary** if a `docs/guides/blog-glossary.md` exists in the project root. Apply its three rules (full-text replacement / first-occurrence expansion / keep-as-is). Ask the user about terms not in the glossary.
- No sensitive info (API keys, passwords, internal URLs)

Show the full draft and incorporate feedback.

## Step 5: Excerpt

Read `reference/excerpt-rules.md`. Generate 2 candidates:
- A: problem-framing ("X was the problem / had to solve Y")
- B: result-first ("Pulled off X. The reason was unexpectedly...")

```
[Excerpt candidates]

A: {candidate A}
B: {candidate B}

A/B or your own (Enter = A):
```

Save selection as `EXCERPT`.

## Step 6: English translation (every category)

After the Korean version is finalized, generate the English version:
- Natural English tech blog tone (not literal translation)
- Keep technical terms in English
- Generate `EN_TITLE`, `EN_CONTENT`, `EN_EXCERPT` separately

Show and confirm.

## Step 7: SEO metadata

Auto-generate, quick confirm:
- `slug`: URL-safe English (lowercase, hyphens, no non-ASCII)
- `seo_title`: under 60 chars
- `seo_description`: under 160 chars
- `tags`: 3–6 relevant tags

Ask: "SEO settings OK?"

## Step 8: Body image generation

Branch by category:
- `build-log` / `tech`: render a card for each `IMAGE_PLACEHOLDER_N` from Step 4
- `til` / `essay`: skip (cover only in Step 9)
- `biz`: ask user "Add card images to the body?"

**Card type selection:**

| Situation | Card |
|---|---|
| Data table, 3+ rows | Light Frame |
| Flowchart / sequence | Dark Frame (FLOW) |
| Item-by-item comparison | Light Frame |
| Status checklist | Light Frame (with status badges) |
| Schema / spec definition | Dark Frame (SCHEMA) |
| Rejection / error criteria | Dark Frame (REJECT) |
| Schedule / timeline | Light Frame |

Call `render_light_card()` / `render_dark_card()` from `scripts/render_cards.py`. PNG output goes to a configurable temp dir (default: system temp).

Collect each image as `body_images: [{local_path, filename, placeholder}]`.

## Step 9: Cover image

Call `create_cover(SLUG, IMG_SEED)` from `scripts/render_cover.py`.

Curve type is `IMG_SEED % 4` (s-wave / arch / double-wave / diagonal).

## Step 10: Storage upload + DB save

Pre-check slug duplication via MCP:

```sql
SELECT id, title, slug FROM blog_posts WHERE slug = '<slug>';
```

On duplicate, append `-2`, `-3`, etc., and inform the user.

Build a JSON payload and run `scripts/save_post.py`:

```bash
python scripts/save_post.py --input /path/to/payload.json
```

The script:
1. Uploads body images → receives URLs → replaces `IMAGE_PLACEHOLDER_N` markers
2. Uploads cover → sets `featured_image_url`
3. INSERT (or UPDATE) into `blog_posts` with `Prefer: return=representation`
4. Outputs result JSON to stdout

Status is always `draft` on INSERT.

**Explicit user approval required before INSERT.** Ask: "Save to DB. Proceed?"

## Step 11: Publish/schedule options

After save:

```
✅ Saved (draft)
- ID: {id}
- Title: {title}
- Slug: {slug}
- Category: {category}
- Body images: N
- Cover: {featured_image_url}

Next:
1. Publish now
2. Schedule (specify time)
3. Edit further in your blog editor
4. Convert to LinkedIn post (/linkedin)
```

**Option 1 (publish)** via MCP:
```sql
UPDATE blog_posts
SET status = 'published', published_at = now(), scheduled_at = null
WHERE id = '<id>'
RETURNING id, title, status, published_at;
```

**Option 2 (schedule)** — ask for time, then via MCP:
```sql
UPDATE blog_posts
SET status = 'scheduled', scheduled_at = '<iso-datetime>'
WHERE id = '<id>'
RETURNING id, title, status, scheduled_at;
```

---

## Confirmation rules

| Step | Mode |
|---|---|
| 1. Argument parsing | Auto — report mode only |
| 2. Context gathering | Auto (queries) + Ask (questions) |
| 3. Title / outline | **Confirm** |
| 4. Korean body | **Confirm** |
| 5. Excerpt | **Confirm** (Enter = A) |
| 6. English translation | **Confirm** |
| 7. SEO | Quick confirm |
| 8. Body images | Auto (build-log/tech) / Skip (til/essay) / **Confirm** (biz) |
| 9. Cover | Auto |
| 10. DB save | **Confirm** — explicit approval before INSERT |
| 11. Publish/schedule | Auto — present options, act on selection |

**Never ask in auto steps:**
- No "Shall we start?" / "Proceed?" warmup questions
- No pauses between sub-steps of context gathering
- No re-asking questions already answered via $ARGUMENTS

Short confirmations like "yep", "go", "ok" → proceed immediately.

---

## Notes

- **Never save body via SQL** — always Python REST (`scripts/save_post.py`)
- The Supabase anon key cannot overwrite an existing Storage object. On re-save, bump the filename version (`v2`, `v3`).
- Korean fonts are searched per platform (Malgun Gothic on Windows, Apple SD Gothic Neo on macOS, NanumGothic on Linux). Falls back to PIL default if none found.
- Temp paths default to the system temp directory (`tempfile.gettempdir()`).
- Python deps: `pip install requests Pillow`
- Order: Korean → English → save (English must be based on the finalized Korean).
