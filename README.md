# Exclusion Screening Checker

A static web page that checks names against the HHS-OIG LEIE exclusions list,
plus a GitHub Actions job that refreshes the data automatically.

## Files
- `index.html` – the page (matching runs in the visitor's browser)
- `fetch_leie.py` – downloads OIG's CSV and writes `data/leie.json` + `data/meta.json`
- `.github/workflows/update.yml` – runs the script daily; commits only if OIG's file changed
- `data/` – starts with 3 fake sample records; replaced by real data on the first run

## Setup (about 5 minutes)
1. On GitHub, create a new repository (public is simplest for free Pages).
2. Upload everything in this folder (keep the `.github` folder structure).
3. Repo **Settings → Pages**: Source = "Deploy from a branch", Branch = `main`, folder = `/ (root)`. Save.
4. Repo **Settings → Actions → General → Workflow permissions**: choose "Read and write permissions". Save.
5. Repo **Actions** tab → "Update LEIE data" → **Run workflow** (this pulls the real list now).
6. After ~1 minute your site is live at `https://<your-username>.github.io/<repo-name>/`.

## Test locally
    python -m http.server 8000      # then open http://localhost:8000
    python fetch_leie.py            # pull real data

## If the download fails
OIG may change the file link. Open https://oig.hhs.gov/exclusions/exclusions_list.asp,
copy the link for the "LEIE Database" CSV, and paste it into `LEIE_URL` in `fetch_leie.py`.

## Notes
- OIG refreshes the full list monthly; daily runs just check for a new file.
- Matches are leads, not proof. Verify hits at exclusions.oig.hhs.gov.
- Public repo = public site. Don't put anything private in the repo; user-entered names stay in the browser.
