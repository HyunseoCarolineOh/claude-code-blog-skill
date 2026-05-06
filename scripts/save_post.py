"""
Save a blog post to a Supabase `blog_posts` table.

The script:
  1. Uploads body images to Supabase Storage and substitutes IMAGE_PLACEHOLDER_N markers
  2. Uploads the cover image and uses it as `featured_image_url`
  3. INSERTs (or UPDATEs) the row via the PostgREST endpoint
  4. Prints the result JSON to stdout

Usage:
    python save_post.py --input /path/to/payload.json

Required environment variables:
    SUPABASE_PROJECT_ID    e.g. abcdefghijklmnop
    SUPABASE_ANON_KEY      anon key, protected by RLS

Optional environment variables:
    BLOG_TABLE             default: blog_posts
    STORAGE_BUCKET         default: blog-images

JSON input schema:
{
  "mode": "insert" | "update",
  "post_id": "<uuid>"                       # required when mode == "update"
  "title": str,
  "slug": str,
  "content": str,                            # may contain IMAGE_PLACEHOLDER_N markers
  "excerpt": str,
  "category": str,                           # build-log/tech/til/biz/essay
  "tags": [str],
  "seo_title": str,
  "seo_description": str,
  "translations": {"en": {"title": ..., "content": ..., "excerpt": ...}},
  "cover_image": {"local_path": str, "filename": str},                # optional
  "body_images": [                                                     # optional
    {"local_path": str, "filename": str, "placeholder": str}
  ]
}

INSERT mode forces status to 'draft'.
UPDATE mode does not change status (publish/schedule are handled outside this script).

Output (stdout):
{
  "id": "...", "slug": "...", "status": "draft",
  "featured_image_url": "...",
  "body_image_urls": ["...", ...]
}
"""
import argparse
import json
import os
import sys
from datetime import datetime, timezone

import requests


# ── Configuration via environment ────────────────────────────────────────────
PROJECT_ID = os.environ.get("SUPABASE_PROJECT_ID")
ANON_KEY   = os.environ.get("SUPABASE_ANON_KEY")
TABLE      = os.environ.get("BLOG_TABLE", "blog_posts")
BUCKET     = os.environ.get("STORAGE_BUCKET", "blog-images")

if not PROJECT_ID or not ANON_KEY:
    sys.stderr.write(
        "Error: SUPABASE_PROJECT_ID and SUPABASE_ANON_KEY environment variables are required.\n\n"
        "  export SUPABASE_PROJECT_ID=your-project-ref\n"
        "  export SUPABASE_ANON_KEY=your-anon-key\n\n"
        "On Windows PowerShell:\n"
        "  $env:SUPABASE_PROJECT_ID = 'your-project-ref'\n"
        "  $env:SUPABASE_ANON_KEY   = 'your-anon-key'\n"
    )
    sys.exit(1)

SUPABASE_URL = f"https://{PROJECT_ID}.supabase.co"


def upload_image(local_path, filename):
    """Upload a PNG to Storage and return its public URL."""
    upload_url = f"{SUPABASE_URL}/storage/v1/object/{BUCKET}/{filename}"
    with open(local_path, "rb") as f:
        resp = requests.post(
            upload_url,
            headers={
                "Authorization": f"Bearer {ANON_KEY}",
                "Content-Type": "image/png",
            },
            data=f.read(),
        )
    if resp.status_code in (200, 201):
        return f"{SUPABASE_URL}/storage/v1/object/public/{BUCKET}/{filename}"
    raise RuntimeError(f"Upload failed ({filename}): {resp.status_code} {resp.text}")


def save_post(data):
    body_image_urls = []
    content = data.get("content", "")

    for img in data.get("body_images") or []:
        url = upload_image(img["local_path"], img["filename"])
        body_image_urls.append(url)
        if img.get("placeholder"):
            content = content.replace(img["placeholder"], url)

    cover_url = None
    if data.get("cover_image"):
        cover_url = upload_image(
            data["cover_image"]["local_path"],
            data["cover_image"]["filename"],
        )

    payload = {
        "title":   data["title"],
        "slug":    data["slug"],
        "content": content,
        "excerpt": data.get("excerpt"),
        "category": data["category"],
        "tags":    data.get("tags") or [],
        "seo_title":       data.get("seo_title"),
        "seo_description": data.get("seo_description"),
        "translations":    data.get("translations"),
    }
    if cover_url:
        payload["featured_image_url"] = cover_url

    headers = {
        "Authorization": f"Bearer {ANON_KEY}",
        "apikey":        ANON_KEY,
        "Content-Type":  "application/json",
        "Prefer":        "return=representation",
    }

    if data.get("mode") == "update":
        post_id = data["post_id"]
        url = f"{SUPABASE_URL}/rest/v1/{TABLE}?id=eq.{post_id}"
        payload["updated_at"] = datetime.now(timezone.utc).isoformat()
        resp = requests.patch(url, headers=headers, data=json.dumps(payload))
    else:
        url = f"{SUPABASE_URL}/rest/v1/{TABLE}"
        payload["status"] = "draft"
        resp = requests.post(url, headers=headers, data=json.dumps(payload))

    if resp.status_code not in (200, 201):
        raise RuntimeError(f"DB save failed: {resp.status_code} {resp.text}")

    rows = resp.json()
    row = rows[0] if isinstance(rows, list) else rows

    return {
        "id":   row.get("id"),
        "slug": row.get("slug"),
        "status": row.get("status"),
        "featured_image_url": row.get("featured_image_url"),
        "body_image_urls": body_image_urls,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="JSON input file path")
    args = parser.parse_args()

    with open(args.input, encoding="utf-8") as f:
        data = json.load(f)

    try:
        result = save_post(data)
    except Exception as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False))
        sys.exit(1)

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
