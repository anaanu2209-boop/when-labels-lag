# Late signals

When demand reports arrive late, can a forecast still tell us how uncertain it is?

**New here?** Open this clone in Codex and type **`setup`**. You’ll get an explanation in plain language, a technical research walkthrough, Docker checks and a guided experiment. For a terminal start run `python3 tools/setup.py` or follow the [step-by-step guide](SETUP.md).

**001 · stats1 · Provisional pilot**

Online regression · Capital Bikeshare · 731 days

[Research and references](RESEARCH.md) · [Decisions and next steps](HANDOFF.md) · [Data provenance](data/README.md)

## Run this project

From this directory, run the following with Docker Compose v2. The first build needs the pinned base image and Python packages. The experiment runs locally from the bundled snapshot.

```sh
docker compose up --build -d --wait
docker compose exec -T app python -m unittest -v
```

Open [the idea](http://127.0.0.1:8771/forecast/idea) or [the working experiment](http://127.0.0.1:8771/forecast/poc). Browse [the thesis](http://127.0.0.1:8771/forecast/thesis), [references](http://127.0.0.1:8771/forecast/references), [methods](http://127.0.0.1:8771/forecast/knowledge), [future work](http://127.0.0.1:8771/forecast/future) and [knowledge map](http://127.0.0.1:8771/map). Change a control to update the URL, then export JSON or CSV. The service binds to 127.0.0.1 on port 8771. Stop this project with `docker compose down`.

## Verify and maintain

- Run `python3 -B -m unittest -v` from this directory for the standard-library tests. The image also runs the tests at build time. The target runtime is Python 3.12.
- For optional browser checks use Node 22 and Chrome. Run `npm install --ignore-scripts` followed by `npm test` with the app running. These checks exercise both viewport sizes, routing, plots, reset and downloads.
- [lab.py](lab.py) and [server.py](server.py) implement the bounded read-only API. Check [health](http://127.0.0.1:8771/health) and [default JSON](http://127.0.0.1:8771/api/forecast). The UI, plots and study text live in [public/app.js](public/app.js). No separate web server or package installation is needed for the UI.
- The GitHub Actions workflow builds and tests this directory alone. Git hosting is optional. Review source terms, scientific claims and licensing before publishing. This package grants no new license to third-party data.

## Reproduce the analysis

Use a disposable copy for regeneration. The scripts can replace the supplied results. Preserve the starting snapshot and record software versions, seeds and differences before adopting a new dataset.

Run `python3 tools/bikes.py` to regenerate the daily series from UCI. For the independent regression and score checks, install `tools/requirements.txt` in a Python 3.12 virtual environment and run `python tools/verify.py`.
