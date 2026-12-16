# CLAUDE.md — aiimplementation.online

Zero-build static site (plain HTML/CSS/JS, no bundler). Deployed on Vercel,
auto-deploys on every push to `main`. Direct-to-`main` is this repo's normal
workflow — no PR required for routine post publishing.

## Weekly publish: keep the homepage in sync (IMPORTANT)

Each week's posts are published by updating the section pages **and** the
homepage. The homepage is easy to forget because older instructions only
covered the section pages — don't. A publish is not complete until all three
levels below are updated for every section that got a new post that week:

1. **New post file** — `posts/<section>/YYYY-MM-DD-slug.html`
   (`<section>` is one of `senior-housing`, `insurance-coverage`, `governance`).
   Copy an existing post as the template; relative paths are `../../`.

2. **Section page** (`senior-housing.html` / `insurance-coverage.html` /
   `governance.html`): update the **Latest** teaser block to the new post, and
   add a new newest-first `<li>` to the **Archive** list. Last week's Latest
   moves down into Archive.

3. **Homepage** (`index.html`): since Dec 15, 2026 each of the three section tiles
   (`.card.card-post`) leads with that section's latest post: the date, the post
   title as the headline (linked), the post's own meta description as the summary,
   and a "Read it" link, followed by the "Enter the ... section" link.

   Refresh the tiles by running `python3 scripts/home_tiles.py` from the repo root
   after the new post files exist. It reads each section's newest post file, so the
   tiles are hardcoded HTML (good for SEO) but filled in by the script. Check with
   `python3 scripts/home_tiles.py --check`. If the homepage isn't updated, the
   section pages will show the new post but the front page will still show last
   week's. That's the bug this checklist exists to prevent.

   Then, below the cards, `index.html` has a **`.home-archive`** section with
   one `.archive-col` per section (the smaller "The archive" tiles). Move the
   post that was in that section's card *last* week to the **top** of its
   `.archive-col` list (newest first), same `<li>` shape as the section-page
   Archive:

   ```html
   <li><a href="posts/<section>/YYYY-MM-DD-slug.html">Prior Post Title</a><span class="archive-date">MONTH D, YYYY</span></li>
   ```

   So each week the card's outgoing Latest lands in the homepage archive tile,
   mirroring how it moves into the section page's Archive list.

4. **Run the SEO script** — `python3 scripts/seo.py` from the repo root, before
   committing. It adds canonical/Open Graph/JSON-LD tags and the Starter Packet
   signup box to any new post, and regenerates `sitemap.xml`, `feed.xml`, and
   `llms.txt`. It is idempotent, so running it every week is safe. Commit the
   regenerated files with the post.

When applying a pre-built weekly patch that only touches the section pages and
post files, update `index.html` yourself in the same commit: run
`python3 scripts/home_tiles.py` for the three section tiles, and update the `.home-archive` tiles, so the homepage doesn't
fall behind.

## Verifying a homepage change

`python3 -m http.server 8000`, open `index.html`, confirm one row of three
cards, each showing the correct latest date/title linking to the right post.

## Scope discipline

Routine publishing touches only the files above. Don't edit unrelated content,
`governance.html`'s non-Latest sections, Substack, or LinkedIn unless asked.

## Weekly AI Radio episode

Each week's AI Radio is published with one command from the repo root; it does
the page, the archive, the homepage band, and the podcast feed:

```
python3 scripts/radio.py --mp3 <episode>.mp3 --notes show_notes.json --cover <cover>.jpg
python3 scripts/seo.py
```

It writes `radio/<date>-<slug>.html`, `audio/<date>-<slug>.mp3`,
`images/radio-<date>-<slug>.jpg`, and regenerates `ai-radio.html` and `radio.xml`.
Since Dec 15, 2026 the homepage does not show AI Radio (Ken's call): `radio.py` never
adds a band to `index.html` and removes one if it finds it. The radio pages stay live. Then `seo.py` adds Plausible and refreshes
the sitemap and `llms.txt`. Commit everything, including the MP3 (about 15 MB, fine for
GitHub and Vercel). The show notes JSON must have `show_title`, `show_duration`,
`two_sentence_summary`, `date_of_generation` and `timecoded_transcript`.
