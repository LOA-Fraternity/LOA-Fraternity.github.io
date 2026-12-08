# LOA website (Lambda Omega Alpha, UT Austin)

Plain HTML, CSS and JavaScript. No build step, nothing to install. Everything the public sees lives in `docs/`.

## Preview on your Mac
1. Open Terminal.
2. Run: `cd ~/loa-alumni/website/docs && python3 -m http.server 8787`
3. Open http://localhost:8787 in your browser. Press Ctrl+C in Terminal to stop.

## What lives where
- `docs/index.html`, `events.html`, `photos.html`, `directory.html`, `alumni.html`, `give.html`: the six pages.
- `docs/data/site.json`: contact email, donation handles, social links, the four home page numbers, menu labels, footer text.
- `docs/data/events.json`, `alumni.json`: lists the pages read. Do not edit by hand, use the scripts below.
- `docs/data/photos.json`: one entry per photo. You may edit the `label` and `album` words by hand (see Photo labels and albums).
- `docs/data/scripture.json`: the 366 daily verses. `docs/data/spotlight.json`: the member of the week.
- `docs/js/site.js`: the menu and footer shown on every page, theme switch, scroll motion. Edit the menu or footer in `site.json` and it changes everywhere.
- `docs/css/style.css`: colors and sizes are listed at the top.
- `scripts/`: the helper scripts. `.github/workflows/update-events.yml`: the daily events refresh.

## Add photos
`python3 scripts/add_photos.py /path/to/folder/of/photos`
It removes hidden location data, makes a large and a small copy, and adds them to the gallery. Add `--date 2026-10-25` if a photo has no date inside it. The 45 photos now on the site were approved by the chapter president. To remove one, delete its file from `docs/assets/photos` and `docs/assets/thumbs` and its entry from `docs/data/photos.json`.

## Photo labels and albums
The date in `photos.json` is when the photo was saved to a phone, so it is not always when it was taken. Each photo has two words you can edit by hand in `docs/data/photos.json`:
- `"label"`: a caption shown under the photo and in the viewer. Empty means no caption. Example: `"label": "Retreat 2026"` or `"label": "Founders, 1990s"`.
- `"album"`: the heading it sits under in the gallery. It starts as the month and year. Change that one word to move a photo to another album. The album `From the archives` is shown last, with the note "Undated prints from the 1990s and early 2000s". Nine scanned prints are in it now.

## Scripture of the day
The home page shows one verse a day, picked in the browser from the date (Texas time), so everyone sees the same verse and nothing runs on a server. Text is the Douay-Rheims Bible (public domain), read from Project Gutenberg ebook 1581: https://www.gutenberg.org/cache/epub/1581/pg1581.txt. References use that book's own names and numbering (for example Isaias, and Psalm 22 for "The Lord ruleth me"). Day 1 is Jan 1 and Feb 29 has its own verse.
To show it on another page, add `<div data-scripture></div>` where you want it and load `js/site.js` and `js/pages.js`.
To swap a verse: open `scripts/build_scripture.py`, change that reference in the `REFS` list (keep 366 and no repeats), then run `python3 scripts/build_scripture.py` (it downloads the text; or pass a saved copy of the file as an argument).

## Member of the week
Add one entry to the list in `docs/data/spotlight.json`, copying the example: `week_start` (the Monday, as `2026-12-14`), `name`, `class` (Greek letters, can be empty), `role`, `year_major`, `hometown`, `blurb` (2 or 3 short sentences), `photo` and `linkedin` (both can be empty). Put the photo in `docs/assets/spotlight/` and write `"photo": "assets/spotlight/name.jpg"`. The home page shows the entry whose Monday is the most recent one on or before today. If there is none, it shows the newest entry labelled "Member spotlight". An empty photo shows the crest.

## Events
They update by themselves every day once the site is on GitHub. To add or change an event, edit the Google Calendar for loa@utcatholic.org. To make an event show under the Alumni filter, put the word "Alumni" in its title in the LOA Google Calendar. To refresh by hand: `python3 scripts/build_events.py`. The script shows the next 180 days and handles weekly repeats.

## Member directory
Edit the Google Sheet. The site only links to it (and tries to show a preview). Nothing from the sheet is copied here. People ask Google for access and the chapter approves them.

## Refresh the alumni list
`python3 scripts/build_alumni.py` reads the private tracker workbook (read only) and writes first name, last name, class, city and state only. It skips anyone marked Do Not Contact. No phone numbers or emails.
Privacy note: the alumni list currently shows name, class and city only. Rerun the script after the roster changes, then publish again.

## Donation handles and social links
Open `docs/data/site.json`. Type the Zelle, Venmo and Cash App handles into the `give` section and paste social links into `social`. Empty means "coming soon" or hidden.

## Swap the hero photo
In `docs/index.html`, find `assets/photos/2026-05-01_02.jpg` in the line with `class="hero-bg"` and change the file name. The hero now is the chapel group shot (`2026-05-01_02.jpg`). The three small floating photos in the `collage` block just below are `2026-10-17_01.jpg`, `2026-12-05_01.jpg` and `2026-09-27_01.jpg`. The five page cards further down use thumbs `2026-10-25_04`, `2026-09-08_01`, `2026-11-15_02`, `2026-09-07_04` and `2026-10-25_05`.

## Publish on GitHub Pages
1. Make a GitHub account and a new repository (for example `loa-website`).
2. Put the contents of this `website` folder in it (so `docs/`, `scripts/` and `.github/` are at the top).
3. GitHub Pages can only serve the top folder or a folder named `docs`. So rename `site` to `docs`, then in the repository go to Settings, Pages, choose "Deploy from a branch", branch `main`, folder `/docs`. Also change `docs/` to `docs/` in `.github/workflows/update-events.yml` and in the `OUT`/`ROOT` paths at the top of the three scripts.
4. Wait a minute. Your site appears at `https://<your-name>.github.io/<repo-name>/`. All links are relative, so the subfolder is fine.
5. Settings, Actions, General: allow "Read and write permissions" so the daily events update can save.

## Notes
- Never put passwords or keys in this folder.
- This is not an official UT Austin site and uses no UT logos.
