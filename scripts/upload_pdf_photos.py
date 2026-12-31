import os, re, io, hashlib, mimetypes, requests, fitz
from PIL import Image

PDF = "ankush hotal.pdf"
BASE = os.environ["SUPABASE_URL"].rstrip("/")
KEY = os.environ["SUPABASE_SERVICE_ROLE_KEY"]
BUCKET = "hotel-tulsi-photos"
if not KEY:
    raise SystemExit("Missing GitHub Actions secret SUPABASE_SERVICE_ROLE_KEY")

doc = fitz.open(PDF)
seen, images = set(), []
for page_no, page in enumerate(doc, 1):
    for info in page.get_images(full=True):
        xref = info[0]
        if xref in seen:
            continue
        seen.add(xref)
        item = doc.extract_image(xref)
        raw = item["image"]
        try:
            im = Image.open(io.BytesIO(raw))
            if im.width < 250 or im.height < 180:
                continue
            if im.mode not in ("RGB", "L"):
                im = im.convert("RGB")
            out = io.BytesIO()
            im.save(out, format="WEBP", quality=86, method=6)
            data, ext, mime = out.getvalue(), "webp", "image/webp"
        except Exception:
            continue
        digest = hashlib.sha1(data).hexdigest()[:12]
        images.append((f"hotel-{len(images)+1:02d}-{digest}.{ext}", data, mime, page_no, im.width, im.height))

if not images:
    raise SystemExit("No extractable photographs found in PDF.")

headers = {"apikey": KEY, "Authorization": f"Bearer {KEY}"}
# Put the first image in the hero, second in about, and every extracted image in gallery.
rows = []
for i, (name, data, mime, page_no, width, height) in enumerate(images):
    path = f"pdf-extracted/{name}"
    upload = requests.post(
        f"{BASE}/storage/v1/object/{BUCKET}/{path}",
        headers={**headers, "Content-Type": mime, "x-upsert": "true"},
        data=data, timeout=120
    )
    if upload.status_code not in (200, 201):
        raise SystemExit(f"Storage upload failed for {name}: {upload.status_code} {upload.text[:500]}")
    public_url = f"{BASE}/storage/v1/object/public/{BUCKET}/{path}"
    section = "hero" if i == 0 else ("about" if i == 1 else "gallery")
    rows.append({
        "section": section, "title": f"Hotel Tulsi photo {i+1}",
        "storage_path": path, "public_url": public_url,
        "alt_text": f"Hotel Tulsi photograph {i+1}", "sort_order": i+1,
        "is_active": True
    })

# Upsert by storage_path so reruns do not create duplicate rows.
for row in rows:
    resp = requests.post(
        f"{BASE}/rest/v1/site_photos?on_conflict=storage_path",
        headers={**headers, "Content-Type": "application/json", "Prefer": "resolution=merge-duplicates,return=minimal"},
        json=row, timeout=60
    )
    if resp.status_code not in (200, 201, 204):
        raise SystemExit(f"Database insert failed: {resp.status_code} {resp.text[:500]}")
print(f"SUCCESS: uploaded {len(images)} photos from {PDF} to Supabase Storage and site_photos.")
for row in rows:
    print(f'{row["section"]}: {row["public_url"]}')
