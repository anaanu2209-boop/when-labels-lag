# 001 · Late signals

Provisional pilot for stats1 · 2026-12-31 · Assistant proposal

## Decision and evidence

A mobility operator needs an interval for daily demand when final reports are late. Test whether updating a residual quantile helps compared with a rolling or frozen radius on the same forecast. Use online ridge and last-week baselines. [UCI daily rentals](https://doi.org/10.24432/C5W894) supply counts for 2011–2012. Dates of release are simulated. [Adaptive inference](https://proceedings.neurips.cc/paper/2021/hash/0d441de75945e5acbc865406fc9a2559-Abstract.html) and [delay analysis](https://arxiv.org/abs/2609.07251) are prior work. The proposed question concerns an operational acceptance test. Data from the topic folder are still missing.

## Pilot result

Take 2011 as initialization and replay 366 days of 2012. Target 90%, 90 residuals, adaptive gain 0.02, extra delay two days. Adaptive coverage was 89.07% versus rolling 89.62%. Worst 28-day coverage was 78.57% versus 75%. Adaptive minus rolling mean interval score was +123 rentals (higher is worse). The descriptive 95% paired block range was approximately −64 to +309. At six days the adaptive minimum fell to 60.71% versus rolling 67.86%. A blanket recommendation to adapt is unjustified. Reference predictions agreed with direct ridge fits.

## Research path

The proposed MSc hypothesis requires at least a three-point minimum-coverage improvement with at most a 5% score increase in new cities. These pilot-informed margins need stakeholder confirmation. A PhD could study abstention with pending labels. No external city, service cost or operator agreement has been secured. Next obtain release timestamps and a validation dataset, then lock the protocol.

## Developer handoff

[Experiment](http://127.0.0.1:8771/forecast/poc) · [Thesis](http://127.0.0.1:8771/forecast/thesis) · [References](http://127.0.0.1:8771/forecast/references) · [Map](http://127.0.0.1:8771/map)

Read the [research record](RESEARCH.md) for hypotheses, analysis limits, references and next tests. This exploratory pilot has no confirmed publication or deployment approval.

## Decision log

- 2026-12-31 · Provisional public-data study selected while the topic folder was empty. Revisit the choice when source material arrives.
- 2026-12-31 · The owner requested independent project repositories grouped by topic. Preserved this study’s original ID, evidence and limitations. The project now runs on loopback port 8771.
- 2026-12-31 · Added the Codex `setup` prompt and a guided Docker experiment. The helper checks local prerequisites, runs the analysis tests and compares 3 scenarios against the bundled pilot. The research assumptions and next study remain unchanged.
