# TSET-AHIF Project Plan Progress Dashboard — v1.3

A public, always-on web dashboard with two pages (tabs at the top):

- **Project Milestones** — tracks each project-plan milestone from
  **Not Started** (grey) → **In Progress** (yellow) → **Complete** (green),
  in one card per project year, split into **Construction** and
  **Administrative** groups.
- **Construction Progress Images** — a dated photo timeline of the build,
  with each photo group linked to its construction milestone.

It's a static site: `index.html` reads `data/dashboard.json` and
`data/photos.json`. `build_data.py` creates both from the project-plan
spreadsheet and your photos folder. It runs free on GitHub Pages — nothing
to install on a server.

Direct links: add `#milestones` or `#images` to the end of the site address
to open that page directly.

---

## What's in this folder

| File / folder | What it is |
|---|---|
| `index.html` | The dashboard page. |
| `data/dashboard.json` | The data the page displays. **Regenerate this whenever the spreadsheet changes.** |
| `assets/dashboard-graphic.png` | The logo banner at the top of the page (web-sized copy of `Graphics/Dashboard Graphic.png`). |
| `data/photos.json` | The list of photos (date, description, file names) for the Images page. Made by the scripts. |
| `assets/photos/full/` | Web-sized copies of your photos (~2000 px, location data removed). Made by the scripts. |
| `assets/photos/thumbs/` | Small thumbnails for the photo timeline. Made by the scripts. |
| `build_data.py` | Reads the spreadsheet and writes `data/dashboard.json`, then runs `prepare_photos.py`. |
| `prepare_photos.py` | Makes the web-sized photos and `data/photos.json` from your original photos. |
| `requirements.txt` | The Python packages the scripts need (`openpyxl`, `Pillow`). |
| `.nojekyll` | Tells GitHub Pages to serve the files as-is. Keep it. |
| `.gitignore` | Tells GitHub Desktop never to upload the spreadsheet, original photos or Python's temporary files. |
| `README.md` | This file. |

The spreadsheet and your **original** photos do **not** go on GitHub — only the
generated JSON files and the web-sized copies in `assets/photos/` do.

---

## Where the data comes from

- Workbook: `TSET_Project_Plan_Tracking_Data.xlsx`
- Tab: **Dashboard_Data** (headers on row 1)
- Columns used: Year, Project_Type, Project Milestones, Task Assigned to,
  Target Start Date, Target End Date, Actual Start Date, Actual End Date,
  Task Status, Notes

Notes on how the columns are read:

- **Year** — grouped by the "Year N" part (e.g. `2026 - Year 1` → Year 1).
  The calendar year shown on the dashboard is the earliest one typed for that
  year number.
- **Project_Type** — "Construction" or "Administrative"; drives the category pill.
- **Task Status** — must be `Not Started`, `In Progress`, or `Complete`
  (the drop-down values). Anything else is treated as Not Started and listed in
  the dashboard's Data-quality notes.
- **Dates** — real Excel dates are best. Text dates like `3/8/2027` also work.
  `n/a` or blank means "no date yet." An impossible date (e.g. `9/31/2027`)
  is shown as typed and flagged in the Data-quality notes.
- **Notes** — shown when someone clicks a milestone row.

> **Important:** the Dashboard_Data tab is filled by formulas that pull from the
> "Project Plan" tab. The build script reads the values Excel saved with the
> file, so **always open the workbook in Excel and click Save** after editing,
> before running the script. (If a whole year's first milestone goes missing,
> that's the sign the file wasn't saved from Excel.)

---

## Construction photos (v1.3)

**Where the originals go.** Put your original photos (straight from the phone
or camera, any size) in **one** of these folders — the script uses the first
one it finds:

1. `TSET_Project-Plan_Dashboard\Photos\` — **recommended**: it sits next to
   `Data\`, outside the dashboard folder, so the big originals can never be
   uploaded to GitHub by accident.
2. `TSET_progress_dashboard_Live\photos\` — also works. The `.gitignore`
   file keeps GitHub Desktop from uploading this folder.

**How to name each photo:** `YYYY-MM-DD_Short-description.jpg`

| File name | Shows on the dashboard as |
|---|---|
| `2026-10-28_Foundation-1.jpeg` | Oct 28, 2026 · "Foundation" · photo 1 of that day's set |
| `2026-12-09_Elevated_Slab.jpeg` | Dec 9, 2026 · "Elevated Slab" |

- Underscores and hyphens become spaces.
- A number at the end (`-1`, `-2`, …) sets the order of photos with the same
  date and description; they're shown together as one group.
- If a name doesn't start with a date, the date the camera saved in the photo
  is used, and a note appears on the Images page.
- JPG, PNG, WebP and TIFF all work. (iPhone HEIC works too if you also run
  `pip install pillow-heif` once; otherwise export as JPG.)

**How photos are linked to milestones.** The page compares the words in the
description with the milestone names in the spreadsheet and picks the best
match (e.g. "Earthworks" and "Foundation" → *Earthwork and Foundation*;
"Steel Erection" and "Elevated Slab" → *Steel Structure Erection & Elevated
Slabs*). So use a word from the milestone's name in each description. A photo
whose description matches no milestone still appears, marked "Not linked to a
milestone".

**What the script does with them.** Each time `build_data.py` runs, it makes a
~2000 px copy (about 0.5–0.8 MB) and a small thumbnail of each photo in
`assets/photos/`, removes location (GPS) and camera details from those copies,
skips photos it has already done, and deletes copies of photos you've removed
or renamed. Your originals are never changed. About 100 photos will be roughly
75 MB on GitHub — well within the free limits.

> Reminder: the site is public. Only add photos that are fine for anyone to see.

---

## Updating the dashboard (each time the spreadsheet or photos change)

1. **Edit and save the spreadsheet in Excel.**
   It lives in `TSET_Project-Plan_Dashboard\Data\`.

2. **Run the build script.** Open a Command Prompt (press the Windows key,
   type `cmd`, press Enter). First move into the live dashboard folder —
   **the script won't run correctly without this step**:

   ```
   cd C:\Users\marlinc\Desktop\TSET_Project-Plan_Dashboard\TSET_progress_dashboard_Live
   ```

   Then run:

   ```
   python build_data.py
   ```

   The script automatically finds the workbook in
   `TSET_Project-Plan_Dashboard\Data\`. To point it at a different file:

   ```
   python build_data.py "C:\path\to\TSET_Project_Plan_Tracking_Data.xlsx"
   ```

   (If you ever move or rename the dashboard folder, change the `cd` path to
   match. If the folder is on a different drive, use `cd /d` instead of `cd`.)

   It prints a summary (milestone counts by status) and any data-quality notes,
   then a photo summary (how many photos, total size, any photo notes).

3. **Send the changes to GitHub with GitHub Desktop:**
   1. Open GitHub Desktop (Current repository: **TSET-Dashboard**).
   2. The **Changes** tab lists every file the script changed, added or
      deleted — `dashboard.json`, `photos.json`, new or removed photos and
      thumbnails. Glance over it.
   3. Bottom left, type a short summary (e.g. `Jan 5 site photos`) and click
      **Commit to main**.
   4. Click **Push origin** at the top.

   The live site refreshes within a minute or two (Ctrl+F5 to force-refresh).

The spreadsheet and your original photos never go to GitHub (the `.gitignore`
file blocks them) — the site only reads the generated files.

(To redo just the photos without touching the milestone data, run
`python prepare_photos.py` from the same folder.)

**First-time setup only:** install the packages the scripts need
(from the same folder):

```
cd C:\Users\marlinc\Desktop\TSET_Project-Plan_Dashboard\TSET_progress_dashboard_Live
pip install -r requirements.txt
```

---

## Previewing on your own computer

Double-clicking `index.html` shows a "Couldn't load data" message, because
browsers block pages opened from disk from reading other files. To preview,
open a Command Prompt and run:

```
cd C:\Users\marlinc\Desktop\TSET_Project-Plan_Dashboard\TSET_progress_dashboard_Live
python -m http.server
```

then open <http://localhost:8000> in your browser. Press Ctrl+C in the
Command Prompt to stop it.

---

## Publishing on GitHub Pages (first time)

1. Sign in at <https://github.com>.
2. Click **+** (top right) → **New repository**.
   - Name it, e.g. `TSET-Dashboard`.
   - Set it to **Public** (required for free GitHub Pages).
   - Leave "Add a README" unchecked. Click **Create repository**.
3. On the new repo's page, click **uploading an existing file**.
4. Open your dashboard folder in File Explorer, select **everything inside it**
   (`index.html`, `README.md`, `build_data.py`, `prepare_photos.py`,
   `requirements.txt`, `.nojekyll`, and the `data` and `assets` folders) and
   drag it into the browser window. **Leave out** a `photos` folder of
   original photos if you keep one in the dashboard folder.
   - `.nojekyll` is a hidden-style file; if you can't see it, turn on
     View → Show → Hidden items in File Explorer.
   - Make sure the folders keep their names: the site must have
     `data/dashboard.json` and `assets/dashboard-graphic.png`.
5. Scroll down and click **Commit changes**.
6. Go to **Settings** (tab at the top of the repo) → **Pages** (left sidebar).
   - Under **Build and deployment → Source**, choose **Deploy from a branch**.
   - Branch: **main**, folder: **/ (root)**. Click **Save**.
7. Wait 1–2 minutes and refresh the Pages settings screen. It will show your
   live link, which looks like
   `https://<your-username>.github.io/TSET-Dashboard/`.

## GitHub Desktop notes

This dashboard folder is a GitHub Desktop *clone* of the repo: GitHub Desktop
watches it and uploads whatever changed when you **Commit** + **Push**.

- **Installing a new version** (e.g. a v1.4 zip from Claude): copy the files
  from the zip into this folder, replacing the old ones, then Commit + Push.
  Replaced, added and removed files are all handled.
- **Undo:** the **History** tab shows every version ever pushed. Right-click a
  commit → **Revert changes in commit**, then Push.
- **Working on another computer, or after editing on github.com:** click
  **Fetch origin** / **Pull origin** first so this folder is up to date.
- **Moving to the final GitHub account:** create the new repo there (Public),
  then in GitHub Desktop use **Repository → Repository settings → Remote** to
  point at the new repo's address, and Push. Turn on Pages in the new repo
  (see "Publishing on GitHub Pages" above, step 6).

**Without GitHub Desktop** (fallback): on github.com, open the matching
folder → **Add file → Upload files** → drag in the new file(s) → **Commit
changes**. Uploading doesn't delete files; to remove one, open it → **⋯** →
**Delete file**.

---

## How the dashboard reads

- **KPI tiles** — milestones complete (with overall %), counts per status, and
  **Past target end**: milestones not marked Complete whose target end date is
  before today (calculated live in the viewer's browser, so it stays current
  even between data updates).
- **Filters** — Year, Category and Status pills. Click to show/hide; every card
  updates. "Show all" resets.
- **Progress by project year** — one bar per year plus an all-years bar,
  showing the share of milestones in each status. Hover for counts;
  "View as table" for the numbers.
- **Year cards** — one per project year, split into Construction and
  Administrative. Each milestone row shows:
  - three progress blocks that fill left to right
    (grey = Not Started, + yellow = In Progress, + green = Complete),
    with the status written beside them;
  - target start – end dates and length in days, plus a red
    "Past target end" tag when applicable;
  - actual start – end dates (— until entered).
  Click a row to see who it's assigned to and its notes.
  "View as table" shows the whole year as a plain table.
- **Data-quality notes** — how to read the page, plus anything odd the build
  script found in the spreadsheet.
- **Camera badge** — a small 📷 count beside a milestone name means it has
  photos. Click the row, then **View photos** to jump to the Images page
  showing just that milestone's photos.

### Construction Progress Images page

- **KPI tiles** — number of photos and their date range, number of photo days,
  how many construction milestones have photos, and the latest photo date.
- **Latest from the site** — the most recent photo, large, with its date,
  description, milestone and that milestone's current status.
- **Filters** — Stage pills (one per milestone that has photos, colored by its
  status) and, once photos span more than one calendar year, Year pills.
  **Newest first / Oldest first** flips the order. "Show all" resets.
- **Photo timeline** — grouped by month, then by date + description, with a
  date badge, the milestone and its status, and the thumbnails. "View as
  table" lists every photo.
- **Photo viewer** — click any photo to open it full screen with its
  description, date and milestone. Use ← / → keys, the arrow buttons, the
  thumbnail strip or swipe (on phones) to move through photos; Esc closes.
  "Open full size" opens the image in its own tab.

---

## Customizing

- **Title:** `DASHBOARD_TITLE` near the top of `build_data.py`.
- **Banner graphic:** replace `assets/dashboard-graphic.png` (keep the name).
- **Colors:** the `:root { ... }` block at the top of `index.html`
  (`--st-ns`, `--st-ip`, `--st-c` are the status colors;
  `--cat-con`, `--cat-adm` are the category colors).
- **Photo sizes:** `FULL_PX`, `THUMB_PX` and the quality settings near the top
  of `prepare_photos.py`.

---

## Version history

| Version | Changes |
|---|---|
| v1.1 | First release: milestone dashboard, build script, README. |
| v1.2 | README: clearer Command Prompt steps (`cd` into the Live folder first). Footer version. |
| v1.3 | New **Construction Progress Images** page (tabs at top): photo timeline, latest-photo feature, stage/year filters, full-screen viewer. New `prepare_photos.py` (run automatically by `build_data.py`) makes web-sized, location-free copies and `data/photos.json`. Milestone rows show a camera badge and a "View photos" link. `Pillow` added to `requirements.txt`. |
