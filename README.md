# Claude Code Blog Publishing Skill

A [Claude Code](https://docs.anthropic.com/claude/docs/claude-code) skill that compresses an 11-step bilingual blog publishing workflow into a single command.

One invocation runs through topic intake, Korean draft, English translation, image generation (table cards + abstract cover), and Supabase storage — with explicit human checkpoints at the five places where a wrong decision would ship externally.

## What it does

```
/blog                         # interactive mode — asks topic, category, audience
/blog from-git                # mines the repo's recent commits for blog material
/blog edit <id-or-slug>       # edits an existing post
/blog tech AsyncIO patterns   # category + topic shorthand
```

For each invocation, the skill:

1. Parses the argument and detects mode
2. Gathers context (conversational questions, git log, or DB lookup)
3. Proposes 3 title candidates from a 5-pattern library and confirms outline
4. Drafts the Korean body in a category-aware tone
5. Generates 2 excerpt candidates (problem-framing vs. result-first)
6. Translates to English (every category)
7. Auto-fills SEO metadata (slug, meta title/description, tags)
8. Renders body card images (Light Frame / Dark Frame) — for `build-log` and `tech` categories
9. Renders an abstract ribbon cover (deterministic from slug hash)
10. Uploads images to Supabase Storage and INSERTs the post as a `draft`
11. Offers publish-now, schedule, edit, or convert-to-LinkedIn

Reads and status changes go through MCP SQL. Body INSERTs and image uploads go through Python REST in a single script — a deliberate hybrid that avoids the quote-escape mess of putting markdown bodies into SQL.

## Installation

This is a **Claude Code frontmatter skill**. Drop it into your global skills directory:

```
~/.claude/skills/blog/                # macOS / Linux
%USERPROFILE%\.claude\skills\blog\    # Windows
```

The directory must contain `skill.md` and the `reference/` and `scripts/` subfolders.

### Python dependencies

```bash
pip install requests Pillow
```

### Configuration (environment variables)

The save script reads credentials from environment variables. Set these before using the skill:

| Variable | Required | Description |
|---|---|---|
| `SUPABASE_PROJECT_ID` | yes | Your project ref (e.g. `abcdefghijklmnop`) |
| `SUPABASE_ANON_KEY` | yes | The anon (public) API key. Protect rows with RLS policies. |
| `BLOG_TABLE` | no | Table name (default: `blog_posts`) |
| `STORAGE_BUCKET` | no | Bucket name (default: `blog-images`) |

### Database schema

The skill expects a `blog_posts` table with these columns. Adapt the SQL below to your project:

```sql
CREATE TABLE blog_posts (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  title text NOT NULL,
  slug text UNIQUE NOT NULL,
  content text,
  excerpt text,
  category text CHECK (category IN ('build-log', 'tech', 'til', 'biz', 'essay', 'scrap')),
  status text CHECK (status IN ('draft', 'scheduled', 'published')) DEFAULT 'draft',
  tags text[] DEFAULT '{}',
  translations jsonb,
  seo_title text,
  seo_description text,
  featured_image_url text,
  published_at timestamptz,
  scheduled_at timestamptz,
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now()
);
```

A public bucket named `blog-images` is also expected for image uploads.

## Repository structure

```
.
├── skill.md                     # 11-step workflow body (loaded by Claude Code)
├── reference/
│   ├── title-rules.md           # 5 title patterns (question / outcome / colon / reversal / series)
│   ├── tone-library.md          # D2 operations style + per-category tone guides
│   └── excerpt-rules.md         # excerpt patterns and 80–120 char rule
└── scripts/
    ├── render_cards.py          # Light Frame / Dark Frame card renderer (Pillow)
    ├── render_cover.py          # Ribbon-curve cover renderer (4 deterministic patterns)
    └── save_post.py             # Storage upload + REST INSERT/UPDATE
```

`skill.md` itself stays around 250 lines. Tone, title, and excerpt rules are loaded from `reference/` only when needed.

## Card renderer notes

The card renderer expects a Korean-capable font. It searches in this order on each platform:

| Platform | Bold | Regular |
|---|---|---|
| Windows | `Malgun Gothic Bold` | `Malgun Gothic` |
| macOS | `Apple SD Gothic Neo` | `Apple SD Gothic Neo` |
| Linux | `NanumGothic-Bold` | `NanumGothic` |

If none are found, it falls back to PIL's default font (Korean text may render as boxes).

Cover curves are deterministic: `md5(slug) mod 4` selects from `s-wave`, `arch`, `double-wave`, `diagonal`. The same slug always produces the same cover.

## Why frontmatter Skill instead of a flat slash command

A long skill needs a place to put tone guides, image code, and storage helpers. The frontmatter form lets `skill.md` reference `reference/` and `scripts/` siblings, keeping the main file focused on the workflow itself. It also exposes `disable-model-invocation` (this skill is gated to explicit calls only) and `argument-hint` for inline UX.

## Author's note

Built as a personal portfolio blog automation. The five human checkpoints — title, body, excerpt, translation, DB write — share one trait: each one, if wrong, ships externally. That number (five, not zero, not one) became the design target.

## License

MIT
