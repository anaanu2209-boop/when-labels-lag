# Late signals · A guided experiment

**A bike operator needs to decide how many bikes to move tonight. Yesterday’s final count is still missing. If the forecast promises to cover nine days out of ten, how badly can it fail during the month the operator needs it most?**

The model draws a band around tomorrow’s expected rentals. A narrow band is useful until it misses. A very wide band can cover nearly everything while telling the operator very little. The research question is whether adjusting the band after a miss still helps when news of the miss arrives late.

## Get it running

For [guided agent setup](#agent-instructions), open the repository locally and send **`setup`** in chat. You can also use the terminal instructions below.

1. Install [Docker Desktop](https://docs.docker.com/get-docker/) for macOS, Windows or Linux if needed. Open it and wait for the engine to start. A local Linux Docker Engine with the [Compose plugin](https://docs.docker.com/compose/install/) also works. Use Linux containers. Check `docker info` and `docker compose version`. In an agent session, reply **Docker is ready** when prompted.
2. In a terminal at the root of this clone, run `python3 tools/setup.py` with Python 3.9 or newer. On Windows use `py -3 tools/setup.py`. The helper uses the standard library. The first Docker build needs network access to fetch the base image and packages. The study data are already here.
3. Open [the working experiment](http://127.0.0.1:8771/forecast/poc) on the machine running Docker. The helper prints the active links. It checks the service, eight routes, browser assets, in-container unit tests and 3 numerical or categorical examples. The checks verify reproducibility of this snapshot. They cannot validate the scientific hypothesis.

**Docker-only route.** If host Python is unavailable, check that Docker uses a local context and port 8771 is free. Run these commands from this repository. The [Compose startup command](https://docs.docker.com/reference/cli/docker/compose/up/) waits for the health check.

```sh
docker compose up --build -d --wait
docker compose exec -T app python -m unittest -v
```

Confirm [health](http://127.0.0.1:8771/health) returns `{"ok":true}`, inspect the [default JSON](http://127.0.0.1:8771/api/forecast) and run the comparisons below in your browser. Use `docker compose down` in this folder to stop this default instance.

## Your first experiment

Each heading opens a reproducible configuration. Predict the change before following the next link. Values below describe the bundled pilot. If your results differ, record the commit and settings before drawing a conclusion.

### 1. [Two extra reporting days](http://127.0.0.1:8771/forecast/poc)

Keep **Online ridge**, **90%**, a 90-day history, two extra days and update rate 0.02. The adaptive band covers 326 of 366 days (89.07%). Its worst 28-day window covers 22 of 28 (78.57%), versus 21 of 28 (75%) for rolling. Look at **28-day coverage**. Each method can have a different worst month.

### 2. [Six extra reporting days](http://127.0.0.1:8771/forecast/poc?delay=6)

Predict which method wins before changing **Extra delay** to **6 days**. Adaptive coverage in its worst window falls to 17 of 28 (60.71%). Rolling covers 19 of 28 (67.86%). Select **Adaptive band** and use the slider to find a miss. Check the date against `known_through` in the CSV.

### 3. [No extra delay](http://127.0.0.1:8771/forecast/poc?delay=0)

Choose **0 days**. Adaptive again has a lower minimum than rolling, 75% versus 78.57%. Zero extra days still means yesterday is the newest observation. A single delay setting can change the story.

### Make the comparison reproducible

Use **View** to change the chart and the slider to inspect one position at a time. **Download results** saves JSON with parameters. **Export rows · CSV** saves the tabular observations for that run. Save the two results separately. Copy the experiment URL to preserve the analysis settings, then choose **Reset**. Local links work on a machine running this project at the specified port.

## Under the hood

### Build the interval without seeing the future

The 731 UCI daily totals span 2011 and 2012. The first year initializes the forecast and error history. Every day in the second year is evaluated in order. At time t with extra delay d the latest known outcome is t − d − 1. The online ridge predictor uses time, seasonality, a weekend flag and four weekly lags. Try the last-week baseline to isolate how much the center of the band matters.

All three rules share that center. Frozen keeps its initial error radius. Rolling takes the absolute residual at rank ceil((n+1)(1−α)), capped to the available history. Adaptive changes α when a past outcome becomes available. With a 10% miss target and gain 0.02, a miss lowers α by 0.018 before clipping. The next radius can widen. A late correction may arrive after conditions have already changed.

### Ask what the apparent win costs

For target miss probability α, interval score adds width to 2/α times the distance outside the band. Lower is better. At two extra days the adaptive rule adds about 123 rentals to average score relative to rolling. The descriptive 95% paired range spans roughly −64 to +309 rentals, using 1,000 circular resamples of 14-day blocks of issued score differences. It includes zero. That uncertainty concerns the score difference, not the worst-month statistic.

These are completed rentals in one system. Stockouts can hide demand. Reporting delays are simulated. The replay cannot establish performance in another city or guarantee coverage for a particular week.

### Follow a setting through the code

The controls in [public/app.js](public/app.js) call [server.py](server.py) with a limited set of parameters. [lab.py](lab.py) validates the choices, computes the response and returns data for the dashboard. Follow `delay` from `OPTIONS` through `predict`, `replay` and `paired_blocks` in `lab.py`. Inspect `data/bikes.csv`, then the future-label invariance test in `test_project.py`. `tools/verify.py` independently checks the online regression against direct solves. The replay runs when settings change.

Read the [data notes](data/README.md), [analysis tests](test_project.py) and [replication instructions](README.md#reproduce-the-analysis) before changing the study. For a small first contribution, make a test that predicts one of the comparisons above before adding a new scenario. Keep the shipped data intact and rerun the tests. Use a separate copy for any offline regeneration.

## What would change the conclusion?

An MSc project could reserve an untouched year per independent city, obtain real release times and compare the two rules at a locked two-day delay. The proposed bar is at least three percentage points better minimum 28-day coverage with at most a 5% increase in score. Failing either condition defeats the proposed release rule. Those margins came after seeing this pilot. Confirm them with operators first. A PhD extension could model when to decline to issue a forecast while critical labels are pending.

## Read the evidence

- **F1** · H. Fanaee-T · UCI, 2013. [Bike Sharing](https://doi.org/10.24432/C5W894). Data · day.csv, 2011–12. Date and daily count extracted under CC BY 4.0. No reporting timestamps supplied.
- **F2** · I. Gibbs & E. Candès · NeurIPS, 2021. [Adaptive Conformal Inference Under Distribution Shift](https://proceedings.neurips.cc/paper/2021/hash/0d441de75945e5acbc865406fc9a2559-Abstract.html). Method · Online adjustment of target miscoverage. The local implementation modifies the update.
- **F6** · T. Gneiting & A. Raftery · JASA, 2007. [Strictly Proper Scoring Rules, Prediction, and Estimation](https://sites.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf). Scoring · Section 6.2 motivates the interval score and its width penalty.

The [full research record](RESEARCH.md) covers the evidence review, assumptions, proposed thesis and references. [HANDOFF.md](HANDOFF.md) records decisions and open questions. From the running application use [Idea](http://127.0.0.1:8771/forecast/idea), [Working POC](http://127.0.0.1:8771/forecast/poc), [Thesis proposal](http://127.0.0.1:8771/forecast/thesis), [References](http://127.0.0.1:8771/forecast/references), [Knowledge](http://127.0.0.1:8771/forecast/knowledge), [Future work](http://127.0.0.1:8771/forecast/future) and the [Knowledge map](http://127.0.0.1:8771/map). Use **Print / save PDF** on a reading page to take a section offline.

## Return tomorrow or troubleshoot

| Goal | Command |
| --- | --- |
| Check prerequisites | `python3 tools/setup.py --check` |
| Start or rebuild | `python3 tools/setup.py` |
| Test a running instance | `python3 tools/setup.py --verify` |
| Stop this instance | `python3 tools/setup.py --stop` |
| Test the guide without Docker | `python3 -m unittest tools.test_setup -v` |

If a different checkout or program owns the default port, leave it running. Use `python3 tools/setup.py --port 18771` and open [this alternate link](http://127.0.0.1:18771/forecast/poc). Substitute 18771 for 8771 in the other URLs and include `--port 18771` on subsequent commands, including `--stop`. This gives the second checkout its own Compose project.

If Docker is unreachable, check `docker context show` and `docker info` in your terminal. A sandbox denial can require local tool approval even with Docker running. A permissions issue on a managed computer may require its administrator. Keep credentials private. For a default-port startup failure inspect `docker compose ps` and `docker compose logs --tail 60 app`. For an alternate port use the same project name with the suffix, for example `docker compose -p anushka-001-late-signals-p18771 logs --tail 60 app`. Verify network access if the image build cannot pull packages. Avoid deleting unrelated images or containers.

## Agent instructions

Open the folder containing `compose.yaml` as a local project. Send **`setup`** as your entire chat message. Each entry below points to the same [shared instructions](AGENTS.md). This guide supplies the project-specific commands, example results and research interpretation.

| Client | Project file | How it reaches the guide |
| --- | --- | --- |
| Codex | [AGENTS.md](AGENTS.md) | Reads the project instructions directly |
| [Claude Code](https://code.claude.com/docs/en/memory) | [CLAUDE.md](CLAUDE.md) | Imports the shared instructions with `@AGENTS.md` |
| [Gemini CLI](https://geminicli.com/docs/cli/gemini-md/) | [GEMINI.md](GEMINI.md) | Imports the shared instructions with `@./AGENTS.md` |
| [Cursor](https://cursor.com/docs/context/rules) | [setup.mdc](.cursor/rules/setup.mdc) | An always-applied project rule recognises the chat request |
| [GitHub Copilot](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions) | [copilot-instructions.md](.github/copilot-instructions.md) | Repository instructions direct an agent to this guide |

For optional [model and effort routing](README.md#choose-a-model-and-effort-for-each-task), send `router on` before your next task and `router off` when finished. Keep the hidden `.agents`, `.codex`, `.cursor` and `.github` directories when moving the project.

Start a fresh session after updating. If automatic instructions are disabled or the shortcut is missed, paste this request.

> Read AGENTS.md and follow SETUP.md for this project. Explain the research, check Docker, start and test the app, then give me the local URL and walk me through the examples.

If asked to install or start Docker, do so on the computer that will run the app and reply **Docker is ready** in the same chat. A remote session's loopback address belongs to that remote environment. For a local launch without agent access, follow the [manual quick start](README.md#manual-quick-start).
