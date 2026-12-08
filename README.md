# Job Feed — Beep backend task

A Python API for searching 325 fictional job posts. It normalizes city aliases, removes duplicate listings and defaults to roles accepting zero or one year of experience.

## Run locally

Requires Python 3.9+; no runtime dependencies.

```sh
python -m pip install pytest
python -m pytest -q
python app.py
```

Open http://localhost:8000/jobs?city=Pune&q=analyst in a browser.

## API

`GET /jobs` returns a JSON array, newest first (ISO dates). Optional parameters:

| Parameter | Meaning |
| --- | --- |
| `city` | Exact normalized city, case-insensitive; aliases accepted |
| `q` | Case-insensitive title substring |
| `fresher_only` | `true` (default) or `false` |

No matches return `200` with `[]`. Invalid boolean values return `400`; unknown paths return `404`; unsupported methods return `405`.

## Design decisions

The core functions remain independent of HTTP. Duplicate identity is company + title + normalized city, retaining the first occurrence as in the starter. Search does not mutate input. Sorting uses the dataset's ISO date strings. The standard-library WSGI server is suitable for this local demo, not production traffic. Data is fictional; no external services are contacted.

## Live Deployment

The backend is deployed on Render.

- Base URL: https://beep-job-feed-backend-s2wn.onrender.com
- Fresher feed: https://beep-job-feed-backend-s2wn.onrender.com/jobs
- Example search: https://beep-job-feed-backend-s2wn.onrender.com/jobs?city=Pune&q=analyst

### Deployment Limitation

The application uses Render's free instance, which spins down during inactivity. The first request after inactivity may take 50 seconds or more.

### Test Results

All six local tests passed, including the three original tests, which remain unchanged. Hidden evaluation tests have not been run.
