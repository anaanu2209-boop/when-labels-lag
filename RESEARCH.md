# Late signals · Research record

When demand reports arrive late, can a forecast still tell us how uncertain it is?

## Knowledge map

- [Evidence](http://127.0.0.1:8771/forecast/references) — Capital Bikeshare
- [Method](http://127.0.0.1:8771/forecast/knowledge) — Online regression
- [Experiment](http://127.0.0.1:8771/forecast/poc) — Delay the arrival of demand labels
- [Decision](http://127.0.0.1:8771/forecast/idea) — When should planners reject a band?
- [Test](http://127.0.0.1:8771/forecast/thesis) — Worst-month coverage and sharpness
- [Unresolved](http://127.0.0.1:8771/forecast/future) — Real release timestamps across cities

## Idea

### The operational decision

A bike-share planner wants a defensible range for tomorrow’s citywide rentals before committing reserve staff. Final counts may arrive days late. A narrow band that misses a surge can be more costly than a wide one. Citywide rentals cannot tell a planner which stations will be empty.

### What is already known

Online adaptation [F2], time-series aggregation [F3] and control-based calibration [F4] already exist. A recent preprint studies delayed feedback explicitly [F5]. The contribution proposed here is an auditable acceptance test for a reporting pipeline. It measures the consequences of late labels for both the learner and its error calibration.

### A falsifiable gap

For a fixed publication delay, can a dispatch analyst identify an update rule that reduces the worst four-week coverage deficit without a material increase in interval score? Studies of long-run average coverage alone do not answer that local decision. This is a candidate applied gap. A systematic search and operator interviews are still needed.

### What the prototype does

Replay the same dates with a weekly baseline or online ridge model. Freeze an error radius, refresh it daily, or adapt its quantile after each delayed observation. Compare all three against exactly the same outcomes [F1]. Download the daily ledger to inspect every miss.

### Try to break the result

Start with the default pilot. Change the delay from two extra days to six, then swap the point model. If the ranking changes, the proposed release rule depends on the data pipeline. A single favourable month is weak evidence for deployment.

## Thesis proposal

### Proposed MSc · A release test for delayed feedback

Primary hypothesis for new cities: at two extra reporting days, adaptive calibration improves minimum 28-day coverage by at least 3 percentage points over rolling calibration, while mean interval score increases by at most 5%. These are proposed engineering margins, selected after looking at this pilot. Confirm their relevance with operators before registration.

### Define the experiment

Unit of replication: city, with one untouched final year per city. Predefine 90% coverage, 90 residuals, gain 0.02 and online ridge. Obtain independently licensed daily demand and availability timestamps. Exclude partial years by a written rule. Reserve prior years for tuning. Run the same time-ordered replay with release times respected. Report unavailable days and refusals to forecast.

### Inference and stopping

Compute paired city differences in minimum coverage and score ratio. Give each city equal weight. Require the lower one-sided 95% limit to exceed +3 points and the upper ratio limit to fall below 1.05. Calibrate a city-level bootstrap in simulation before use. Vary city counts, seasonal dependence and outage lengths until joint power reaches 80% under a justified alternative. If too few independent cities exist, publish descriptive estimates only.

### Stress tests

Compare frozen, rolling, adaptive, weekly and published aggregation or PID baselines [F3, F4]. Vary delay, irregular arrivals, missing days, the update gain, block lengths and holidays. Report width, signed misses and service costs. Mark all additional contrasts exploratory. Check for common shocks across cities before pooling.

### Proposed PhD · Decisions under incomplete feedback

Develop a policy that abstains or widens a band when pending labels hide a change point. Seek a finite-window bound under explicit dependence and bounded delays, and construct counterexamples outside those assumptions. Compare with delay-aware work [F5] and online ensemble baselines [F7] before claiming novelty. Evaluate reserve costs prospectively in shadow mode.

### Deliverables

Months 1–2: review and data agreements. Months 3–5: timestamped benchmark, leakage tests and preregistration. Months 6–9: held-out evaluation and reproducibility report. Release a Python adapter, a negative-results table, an operator brief and a methods manuscript if the evidence supports it.

## Methods and assumptions

### Data contract · [F1]

The UCI day.csv series supplies date and total rentals only. 2011 initializes the model and residual history. Every 2012 date is evaluated once in order. Calendar features are known at issuance. No observed same-day weather, casual counts or registered counts enter the model. The reporting delay is simulated.

### Information boundary

For target index t and extra delay d, the latest known count is t − d − 1. Delays range from zero to six, so t − 7 is always observed. The weekly baseline repeats it. Ridge uses an intercept, time in years, annual sine and cosine, weekend flag and four weekly lags in thousands. Training begins at index 28. Recursive updates solve expanding least squares with unit L2 penalty including the intercept.

### Calibrating the bands

For n available absolute errors use rank ceil((n + 1)(1 − α)), capped to [1,n]. Frozen calibration holds the initial radius fixed. Rolling calibration uses the newest n errors. Adaptive calibration updates α ← clip(α + γ(target miss rate − observed miss), 0.01, 0.50) when the corresponding test label arrives. Lower endpoints stop at zero. Clipping, delay and dependence preclude importing a formal guarantee from [F2].

### Scoring · [F6]

A hit includes both endpoints. Score = width + (2 / target miss rate) × distance outside the band. Smaller scores reward sharp, calibrated forecasts. The worst window is the minimum over 339 overlapping 28-day windows. A poor minimum can occur by chance. Never treat these windows as independent replicates.

### Uncertainty

Use 1,000 paired circular block resamples of the issued daily score differences, blocks of 14 days, seed 2026. The central 95% range is descriptive. It assumes repeatable short-range dependence, wraps December into January and does not refit. Seasonality, tuning and extreme events limit interpretation.

### Reproduce

Run tools/bikes.py to extract dates and counts. lab.py contains predict, replay, paired_blocks and forecast. GET /api/forecast returns all settings and rows. Test leakage by changing every unavailable count and verifying earlier bands remain identical.

## Future work

### 01 · Reproduce independently

A direct ridge solver reproduced recursive predictions at every origin for all three delay settings. Next, replicate the full bands in a different language and obtain actual point-in-time availability. A mismatch in any issued band blocks release.

### 02 · Validate the actual use case

Ask a fleet operator for a delay distribution, demand revisions and shortage costs. If daily citywide data cannot change a staffing decision, redesign around zones and shifts. Test with historical data before any live use.

### 03 · Challenge the model

Benchmark against aggregation, PID and multi-step methods. Add predictive features only when their archived forecast versions are available. Examine event days and shifts separately. Report the null result if adaptation fails.

### 04 · Build a reusable service

Package the replay as a versioned library accepting prediction, issue time, outcome and release time. Add schema validation, revision histories, backfills, drift alarms and a rollback policy. Prove deterministic replay before connecting to a production feed.

## Evidence review · 2026-12-31

The stats1 source folder was empty at intake. This is a provisional public-data pilot.

| IDs | Supports | Does not establish |
| --- | --- | --- |
| [F1](https://doi.org/10.24432/C5W894) | Complete historical daily rental totals | Realistic label latency or station inventory |
| [F2](https://proceedings.neurips.cc/paper/2021/hash/0d441de75945e5acbc865406fc9a2559-Abstract.html), [F3](https://proceedings.mlr.press/v162/zaffran22a.html), [F4](https://proceedings.neurips.cc/paper_files/paper/2023/hash/47f2fad8c1111d07f83c91be7870f8db-Abstract-Conference.html), [F7](https://proceedings.mlr.press/v139/xu21h.html) | Adaptation, aggregation, control and ensemble comparators | Formal coverage for the clipped implementation or superiority to unimplemented baselines |
| [F5](https://arxiv.org/abs/2609.07251) | Prior delayed-feedback research, preprint | Priority for a broad delay method or operational value in bike sharing |
| [F6](https://sites.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf) | Width and out-of-range penalty | A fleet-specific utility function |

Earlier numerical check with NumPy 2.0.2 gave a maximum discrepancy below 1e−6 rentals against direct solves at 703 origins per delay. All 162 settings were checked for score and trailing minimum.

Re-run the search with a second reviewer. Log database-specific strings and screened citations, capture full text and code versions where permitted, trace references forward and backward, and compare with software used by actual operators. For 001, include label revision, delayed online learning and conditional coverage. Ask whether existing tools already answer the intended decision. Revise or retire a proposal if the gap is closed, data access is infeasible or no stakeholder would act differently. Lock thresholds and statistical analysis before acquiring confirmatory results.

Search phrases from the initial review included

- adaptive conformal inference distribution shift
- delayed feedback online conformal forecasting delays coverage
- conformal PID control prediction
- adaptive conformal predictions time series

This targeted review is preliminary. Repeat the literature search, document exclusions and confirm data rights before claiming novelty or preparing a submission.

## References

- **F1** · H. Fanaee-T · UCI, 2013. [Bike Sharing](https://doi.org/10.24432/C5W894). Data · day.csv, 2011–12. Date and daily count extracted under CC BY 4.0. No reporting timestamps supplied.
- **F2** · I. Gibbs & E. Candès · NeurIPS, 2021. [Adaptive Conformal Inference Under Distribution Shift](https://proceedings.neurips.cc/paper/2021/hash/0d441de75945e5acbc865406fc9a2559-Abstract.html). Method · Online adjustment of target miscoverage. The local implementation modifies the update.
- **F3** · M. Zaffran et al. · ICML, 2022. [Adaptive Conformal Predictions for Time Series](https://proceedings.mlr.press/v162/zaffran22a.html). Comparator · Adaptive time-series calibration and aggregation across learning rates.
- **F4** · A. Angelopoulos, E. Candès & R. Tibshirani · NeurIPS, 2023. [Conformal PID Control for Time Series Prediction](https://proceedings.neurips.cc/paper_files/paper/2023/hash/47f2fad8c1111d07f83c91be7870f8db-Abstract-Conference.html). Prior art · Controllers that account for systematic variation in forecast errors.
- **F5** · L. El Halabi & A. Brandt · arXiv, 2026. [Adaptive Conformal Inference Under Delayed Feedback: Coverage Guarantees and a Delay-to-Memory Diagnostic](https://arxiv.org/abs/2609.07251). Preprint · Closely related delay analysis. Forecast horizon and delayed publication at a fixed horizon are distinct mechanisms.
- **F6** · T. Gneiting & A. Raftery · JASA, 2007. [Strictly Proper Scoring Rules, Prediction, and Estimation](https://sites.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf). Scoring · Section 6.2 motivates the interval score and its width penalty.
- **F7** · C. Xu & Y. Xie · ICML, 2021. [Conformal prediction interval for dynamic time-series](https://proceedings.mlr.press/v139/xu21h.html). Comparator · Sequential calibration around ensemble predictors. EnbPI is a future baseline.
