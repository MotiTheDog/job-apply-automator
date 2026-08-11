# Job Apply Automator — Zero API Keys / Zero Tokens

A free, local-first job application assistant for building targeted application packets and safely automating repetitive form filling.

## What this does

- Reads jobs from CSV.
- Scores fit using deterministic keyword rules — **no LLM, no API keys, no paid services**.
- Generates tailored cover notes from templates.
- Tracks application status in a local SQLite database.
- Produces a static HTML dashboard.
- Includes a browser autofill helper/extension for repetitive application forms.
- Keeps a **human approval step before final submission** by default.

## What this intentionally does not do

This project does **not** spam job applications or silently submit forms. Applying to jobs is a real-world side effect, so the default workflow is:

1. prepare application packet
2. open the job/application page
3. autofill known fields
4. user reviews
5. user manually clicks submit

You can change the code for personal experiments, but the safe default is review-first.

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
job-auto init-profile --out profile.yaml
job-auto import examples/jobs.csv
job-auto rank --top 10
job-auto generate --job-id claimglide-ai-engineer
job-auto dashboard --out dashboard.html
```

Open `dashboard.html` in your browser.

## CSV format

```csv
id,company,title,url,location,description
claimglide-ai-engineer,ClaimGlide,AI Engineer,https://example.com/apply,Remote,"prior auth healthcare agent python fastapi"
```

## Browser autofill helper

The `browser-extension/` folder contains a Manifest V3 browser extension. Load it unpacked in Chrome/Chromium:

1. Open `chrome://extensions`
2. Enable Developer Mode
3. Load unpacked → select `browser-extension/`
4. Open an application page
5. Click extension → paste generated JSON from `applications/<job-id>/autofill.json`
6. Click **Fill visible fields**
7. Review manually before submitting

## Safety note

Use this only with accurate profile information and jobs you genuinely want to apply for. Do not misrepresent credentials.
