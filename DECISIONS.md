# Decision log (CSC61304 individual assignment)

Append new entries at the bottom; don't rewrite old ones. If a decision changes, add a new entry
that supersedes the old one. Status: **Confirmed** (you agreed), **Provisional** (proposed, defaults
in place, needs your OK), **Planned** (not implemented yet).

Last updated: 2026-12-17

---

## D-001 Dataset: OpenPowerlifting (Confirmed)
- **Chosen:** OpenPowerlifting bulk CSV, snapshot 2026-11-28 (see `DATA_SOURCE.md`).
- **Why:** real, public domain, 4.08M rows x 42 columns, so far above the brief's minimums (10k records,
  10 predictors). Genuinely messy (36% of Age blank, `Tested` blank means "not tested", mixed `Place` codes,
  4,247 exact duplicate rows). Real named people, so Part G has real material. You find it interesting.
- **Alternatives considered:** Olympic athletes 1896-2016 (271k x 15, borderline on predictor count),
  European Soccer DB (~25k matches, relational, heavy joins), NBA shot logs (~128k, fairly tidy),
  Lichess games (20k x 16, borderline on predictors, probably clean), UCI Dota 2 (115 sparse hero columns,
  too clean), LoL churn on Mendeley (~295k, not checked in depth). Dropped: RecGym (50 sessions of sensor
  streams), Gym Members and Fitbit (under 10k rows), Kaggle 1M "Fitness Tracker" (synthetic).
  These came from web searches and were not downloaded or verified.
- **Checks:** you confirmed the dataset wasn't used in the module.
- ~~**Open:** ask the lecturer whether subsampling a large dataset is acceptable (see D-006).~~ No longer applies: no subsampling (D-015, D-020).

## D-002 Pin the snapshot (Confirmed)
- `openpowerlifting-latest.zip` changes over time, so the report cites the snapshot date 2026-11-28 and the
  zip SHA-256 recorded in `DATA_SOURCE.md`. Raw files in `data_raw/` are never edited.

## D-003 Target: does the lifter make their third deadlift? (Provisional)
- **Target:** `Deadlift3Kg` sign. Negative = failed attempt, positive = made. Binary classification.
- **Why:** close to balanced (about 40% fail), so it works with the brief's imbalance analysis without being
  degenerate. The coaching-assistant use case is easy to explain for stakeholders and the architecture (users,
  feedback loop = did the lift succeed). Safety angle for G3: a model that nudges lifters towards heavier
  attempts could contribute to injury, so a coach stays in charge.
- **Alternatives considered:** DQ / bomb-out target (more imbalance, about 6% DQ, but fewer usable features
  at decision time); talent identification for federations (richer ethics, but a harder target definition).
- **Why not the baseline as headline:** "always predict made" scores about 60% accuracy, so accuracy alone
  is a weak metric. This supports the D2/D4 argument about not choosing a model on accuracy alone.
- **Caveat:** attempt-level data exists on only about 43% of full-power rows.

## D-004 Keep only full-power rows with all three deadlift attempts (Provisional)
- Filter: `Event == "SBD"`, `Deadlift1Kg`, `Deadlift2Kg`, `Deadlift3Kg` all present.
- **Why:** squat and bench come before deadlift in a full-power meet, so those results are legitimately
  known when the third deadlift is chosen. Other events don't have the same sequence.
- **Evidence:** 1,250,050 such rows across all years. No `Deadlift3Kg` value was 0 (checked).

## ~~D-005 Restrict to 2015 onwards~~ (was Provisional; confirmed in D-014)

> **Superseded by D-020** (2026 only).

- ~~**Why:** third-attempt failure rate by decade was 1960s 71%, 70s 75%, 80s 65%, 90s 58%, 2000s 52%, but~~
  ~~2010s 40% and 2020s 39%. Old meets look different, possibly because of rules, equipment or recording~~
  ~~differences (I did not verify the cause). 2015 gives a recent, stable window with enough rows.~~
- ~~**Result:** 1,078,914 rows from 2015 to 2026.~~
- ~~**Open:** 2010 would also be defensible. Say if you prefer it.~~

## ~~D-006 Random sample of 150,000 rows, seed 42~~ (was Provisional)

> **Superseded by D-015**, then D-020 (no subsampling).

- ~~**Why:** the full file is 834 MB. 150k rows is about 15x the minimum, runs quickly for notebook iteration and~~
  ~~model tuning, and is large enough for stable estimates. Documented as a deliberate, justified decision.~~
- ~~**Result:** 150,000 rows x 35 columns. Fail share in the sample 39.08%, close to the population.~~
- ~~**Open:** lecturer confirmation that subsampling is fine. The size is easy to change in the script.~~

## D-007 No cleaning in the build script (Confirmed approach)
- `scripts/01_build_working_sample.py` filters ~~and samples~~ only (sampling removed, D-015). Missing values, duplicates, inconsistent
  categories and outliers stay in `data_work/working_sample.csv`.
- **Why:** B2 (quality assessment) and B3 (preparation) are marked on the evidence in the notebook, so the
  messiness has to be visible there.

## D-008 Leakage columns kept in the sample, dropped in the notebook (Planned)
- `Best3DeadliftKg`, `TotalKg`, `Place`, `Dots`, `Wilks`, `Glossbrenner`, `Goodlift` are all computed from
  the outcome. Using them would leak the label.
- **Why keep them for now:** the notebook can show them being identified and dropped, with the reasoning,
  which is B3 feature selection evidence.
- **Encoding trap:** the sign of `Deadlift3Kg` is the target. Split it into outcome (target) and absolute weight
  (a legitimate feature, since the weight is declared before the attempt) before anything else.
- Fourth attempts were excluded from the sample (99% empty and they don't count to the total).

## D-009 Pseudonymise lifters (Confirmed approach)
- `Name` is replaced by a random integer `lifter_id` at extraction. Kept only so train/test splits can keep
  each lifter on one side. The mapping is not saved.
- **Why:** names are public but personal data, and no model needs them. Use in G2 as an example of data
  minimisation. This is pseudonymisation, not anonymisation: with the raw file, other columns could still
  allow re-identification.

## D-010 Split strategy (Planned)

> **Partly superseded by D-020:** the time split is dropped. Lifters-disjoint and grouped CV still stand.

- ~~Time split: train up to 2024, test on 2025 to 2026.~~ Also keep lifters disjoint between train and test.
- **Why:** a lifter appears about 2.9 times on average (up to 121), so a random row split can let the model
  memorise people. ~~The time split also gives real evidence for Scenario 2 (degradation over time).~~
- Within training, use grouped cross-validation by `lifter_id`.

## D-011 Evaluation (Planned)
- ROC-AUC, precision, recall, F1, confusion matrix, calibration. Report against the 60% majority baseline.
- **Why:** accuracy is weak here (see D-003), and calibration matters because a coach would read
  probabilities.

## D-012 Models (Planned)

> **Model 2 settled as random forest in D-017** (D-026 and D-030 for the tuning and final run).

- Model 1: logistic regression (explainable baseline). Model 2: ~~gradient boosting or~~ random forest.
- **Why:** they differ in interpretability, cost and flexibility, which feeds D3/D4 and Scenario 3.
- Expect modest scores. Judges' decisions and fatigue are not recorded, which caps what any model can do.
  This is an expectation, not a measured result.

## D-013 Tooling and code conventions (Confirmed)
- Python from `ml-code/.venv`: pandas 3.0.6, scikit-learn 1.9.1, matplotlib 3.11.2, ipykernel. No seaborn
  there, so plots use matplotlib only (as in `week4_*.py`). That venv was used read-only, nothing installed.
- Conventions copied from the practicals: imports at top, `#` section comments, `random_state=42`,
  `train_test_split` with `stratify` where it applies, `get_dummies`, `StandardScaler`, the four metrics,
  `Path(__file__)` for file paths, plots saved with `plt.savefig`.
- ~~Still to do: add a `requirements.txt` for the submission.~~ Done (D-029).

---

## Session 2 updates (2026-12-15)

## D-014 Confirms D-003, D-004, D-005, D-008 (Confirmed)
- You confirmed the target (third deadlift made/failed, D-003), the full-power + three-attempts filter (D-004),
  the 2015 cut-off (D-005) and keeping leakage columns until the notebook (D-008). Status of all four is now
  **Confirmed**; their text above is unchanged.

## ~~D-015 Supersedes D-006: use all rows in the window, no subsampling~~ (was Confirmed)

> **Superseded by D-020** (window is 2026 only). The no-subsampling part still stands.

- ~~**Decision:** the working sample is every row from 2015 onwards that passes the D-004 filter: 1,078,914 rows x 35~~
  ~~columns, fail share 39.01%. `SAMPLE_SIZE` and the sampling step were removed from~~
  ~~`scripts/01_build_working_sample.py`.~~
- ~~**Consequence:** the open lecturer question about subsampling (Open question 1) no longer applies.~~
  ~~The 234 MB CSV is git-ignored. The old 150k sample is kept in `_archive/working_sample_150k_seed42.csv`.~~
  ~~Models will be slower to tune than on 150k. That is a practical cost, not measured yet.~~

## D-016 Confirms D-010 and D-011 (Confirmed, 2026-12-15)

> **Partly superseded by D-020:** the time split part of D-010 is dropped.

- Split strategy (time split, lifter-disjoint, grouped CV by `lifter_id`) and evaluation (ROC-AUC, precision,
  recall, F1, confusion matrix, calibration, against the majority baseline) are now **Confirmed**. Original text unchanged.
- `lifter_id` is used only for grouping, never as a feature.

## D-017 Model 2: random forest, with HistGradientBoosting as fallback (Confirmed, 2026-12-15)
- **Updates D-012 (Model 2):** try `RandomForestClassifier` first. If it runs poorly, switch to
  `HistGradientBoostingClassifier`. Model 1 stays logistic regression. Two models in total.
- **Why:** you want to try random forest first. Both give the interpretability / cost / flexibility contrast with
  logistic regression.
- **Open:** "runs poorly" is not yet defined (training time? memory? score?). Fix a threshold before running so the
  switch is a reasoned, documented decision and not a post-hoc choice.
- **Note:** in scikit-learn 1.9.1, `RandomForestClassifier` accepts NaN directly, so imputation is not forced for it.
  Not yet tested on this data.

## D-018 Age: drop rows with missing Age, in the notebook (Confirmed, 2026-12-15)
- **Decision:** drop rows where `Age` is blank, as part of B3 in the notebook (not in the build script, see D-007).
  Reason: age is a relevant predictor of strength.
- **Evidence (working sample, 1,078,914 rows):** Age is blank on 9.0% of rows (about 97k), not the 36% in the raw
  file. Rate by year: 16.6% in 2015, 5.6% to 9.1% since 2018. The 2025 to 2026 test window is 8.5% blank.
  Fail rate is 37.1% where Age is blank vs 39.2% where present, so the missing rows are a bit different but not
  hugely. 11.7% of lifters have no Age on any row.
- **Caveats:** dropping removes more of the early years, and any difference between those rows and the rest is
  not measured. 44% of the Age values that are present are non-integer (e.g. 24.5), which looks like an estimate
  from age class (I did not verify this). Report the before/after row counts and fail rates in the notebook.
- **Not chosen:** imputing, which would add guessed values for a key predictor.

## D-019 Categorical features (Confirmed, 2026-12-15)
- **Keep:** `Country`, top 20 levels plus "Other" (covers 85% of rows). Compute the top 20 from the training
  set only. Blank Country (1.7%) goes into "Other" or its own level, decide in the notebook.
- **Drop:** `Federation` and `ParentFederation` (you are sceptical they add real signal, and they largely
  proxy country and rules). `MeetCountry` (nearly the same as `Country`), `Division` (3,276 messy levels) and
  `MeetName`.
- **`Tested`:** blank means "not tested" (D-001), filled with "No" in the notebook, not in the build script (D-007).
- **Equipment:** keep the column, drop rows where `Equipment` is `Straps` (1 row) or `Unlimited` (1,140 rows),
  in the notebook. Reason given: `Unlimited` looks like a messy category in itself. Fail rate by equipment was
  37.9% Raw vs 50.9% Single-ply across all years (`profile_d3.py`), so the column carries signal.
  `Multi-ply` (7,447 rows) is kept as it was not mentioned. Say if you want it dropped too.
- **Why drop columns in the notebook, not the script:** same reason as D-008, the notebook should show the
  feature selection reasoning (B3).
- **Assumption to check:** I read "meet" as `MeetName` and `MeetCountry`. Say if you meant only one of them.

## D-020 Window: 2026 only; random lifter-disjoint 80/20 split (Confirmed, 2026-12-15)

> **Partly superseded:** row counts by D-028 (100,804 after all cuts). Multi-ply and Month points by D-024 and D-027.

- **Supersedes:** D-005 (2015 cut-off), D-015 (all rows in window) and the time split in D-010. The
  "lifters disjoint" and "grouped CV by `lifter_id`" parts of D-010 stay.
- **Window:** `START_YEAR = 2026` (data runs 2026-01-02 to 2026-11-22). Reason: you want about 100k rows and
  the work does not need to be as robust as the earlier plan.
- **Split:** random 80/20 of lifters (all rows of a lifter on one side), e.g. `StratifiedGroupKFold` or
  `GroupShuffleSplit` with `lifter_id` as the group. Stratify on the target so the fail share matches.
  Tuning uses grouped CV by `lifter_id` within the training part. No row slice is needed for tuning at this size.
- **Rows:** 110,977 in the rebuilt sample. ~~After the agreed notebook cuts: 101,646 after dropping blank Age, then
  101,443 after dropping `Straps`/`Unlimited` (203 rows, 2026 only). 70,579 lifters, fail share 40.19%.
  About 81k train / 20k test rows expected. The earlier D-019 row counts (1,121 / 1,141) were for the 2015+ window.~~
- **Lifters:** 1.44 rows per lifter, but 22,890 lifters have more than one row and make up 53% of rows (max 18),
  so the group split still matters.
- **Gives up:** the "future data" framing and drift evidence for Scenario 2. 2026 is a partial year (to 22 Nov), so
  the data is not seasonally complete (fewer rows in Jan, Jul, Aug). This was not checked for effects.
- ~~**Equipment now:** Raw 89,824, Wraps 7,365, Single-ply 3,842, Multi-ply 412. Multi-ply is thin and may be too
  small to be worth a category, to decide in the notebook.~~ Multi-ply dropped (D-024).
- **Files:** `data_work/working_sample.csv` rebuilt (git-ignored). The previous 2015+ sample moved to
  `_archive/working_sample_2015plus_981k_precuts_1078914rows.csv` (note: that name says 981k but it holds the
  pre-cut 1,078,914 rows).

## D-021 Tuning plan (Confirmed, 2026-12-15)

> **Partly superseded by D-026:** `None` removed from the depth options. Logistic regression always searches.

- **Data:** tune on the full training part (about 81k rows, D-020), no row slice.
- **Logistic regression:** small `GridSearchCV` over `C` (about 0.01, 0.1, 1, 10), scaled features.
- **Random forest:** `RandomizedSearchCV`, 20 draws over `max_depth` (about 6, 10, 15, 20, ~~none~~),
  `min_samples_leaf` (about 1, 5, 20, 50) and `max_features` (`sqrt`, 0.3, 0.5). `n_estimators` fixed at about 200,
  `random_state=42`, `n_jobs=-1`. No `class_weight` (40% fail is mild imbalance).
- **CV:** 5-fold `StratifiedGroupKFold`, group = `lifter_id`. Preprocessing (scaler, Country top 20 + Other)
  inside a `Pipeline` so it is fitted per fold.
- **Selection metric:** ROC-AUC (D-011), threshold 0.5 by default. If a threshold is chosen instead, it comes from
  CV predictions, never from the test set. Precision, recall, F1, confusion matrix and calibration are checked on
  the final model.
- **Evidence for D1:** keep the CV results table and the train vs validation AUC gap for the chosen settings.
  Refit on all training data, evaluate once on the test set.
- **If slow:** drop to 3 folds or 10 draws. Timings not measured yet. The "runs poorly" threshold (D-017) stays
  open on purpose.
- **Note:** you said ROC-AUC was not covered in the module, so how it is explained in the report is still to be
  decided. It remains the tuning metric. The metrics from the practicals (accuracy, precision, recall, F1, see
  D-013) are still reported alongside it, and either could replace it for selection if you prefer.

## D-022 Remaining columns: drop AgeClass, WeightClassKg, Sanctioned; keep Date as Month (Confirmed, 2026-12-15)

> **Partly superseded by D-027:** Month is dropped, so Date is dropped entirely. Dropping the three columns stands.

- **Dropped:** `AgeClass` (coarser copy of `Age`, in range on every row, correlation 0.99 with its midpoint),
  `WeightClassKg` (bodyweight rounded into federation-specific class caps, 74 levels, bodyweight fits its class on
  every row) and `Sanctioned` (868 "No" rows out of 101,443, too rare to learn from).
- **Date:** ~~replaced by `Month` (1 to 11), treated as a category in the pipeline.~~ The raw date is dropped because it
  can act as a meet fingerprint (180 distinct dates, 2,357 distinct meets), which does not generalise.
- **Evidence behind trying Month:** fail rate by month ran from 36.6% (Jan) to 42.5% (Sep). Fail rate also varies
  more across meets with at least 50 rows than chance would give (sd about 0.105 vs about 0.055 expected). That is a
  meet effect, which Month only partly captures. Descriptive figures, not model results.
- **Caveats:** 2026 is a partial year (to 22 Nov) so December is never seen. January, July and August have fewer rows.
  One year of data cannot separate a seasonal effect from a one-off. If Month adds nothing in the models, drop it.
- ~~**Feature set now:** 26 predictors (21 numeric, 5 categorical: Sex, Equipment, Country, Tested, Month). The
  notebook's feature list is updated.~~ 25 predictors after D-027.

## D-023 Positive class = made; clear duplicates; keep Multi-ply (Confirmed, 2026-12-15)

> **Partly superseded:** keeping Multi-ply by D-024. Row counts by D-024 and D-028.

- **Positive class:** the target is now `made_d3` (1 = made the third deadlift, 0 = failed). Replaces `failed_d3`
  in the notebook. Matches the D-003 question wording. Majority class is now the positive class (59.8% made).
- **What changes:** precision, recall and F1 now describe predicting a make. Precision means "when the model says
  go ahead, how often is it right", which fits the safety angle in D-003 (a wrong "will make it" is the costly
  error). ROC-AUC and accuracy do not change when the labels flip, and calibration is mirrored.
- **Watch:** the "always predict made" baseline now has recall 1.0, precision about 0.60 and F1 about 0.75, so F1
  flatters the baseline. Compare models against these baseline numbers, not against zero.
- **Duplicates:** `drop_duplicates()` in the notebook's B3 step, before the split. In this sample: 56 exact
  duplicate rows (110,977 to 110,921), ~~leaving 101,388 rows after the other cuts (D-018, D-019). Replaces the
  101,443 figure in D-020 and D-022.~~
- ~~**Multi-ply:** kept (412 rows before the duplicate drop). It is thin, so its logistic coefficient will be noisy,
  and about 80 rows land in each grouped CV fold.~~ Dropped in D-024.

## D-024 Drop Multi-ply; per-run output folder (Confirmed, 2026-12-15)

> **Partly superseded:** row counts by D-028. The open HistGradientBoosting question is settled by D-025 (keep the forest).

- **Multi-ply:** dropped with `Straps` and `Unlimited` in the notebook's B3 step. Supersedes the "keep" in D-023.
  Equipment is now Raw, Wraps and Single-ply. ~~Rows: 110,977 to 110,921 (duplicates) to 101,591 (Age) to 100,976
  (equipment). About 80.8k train and 20.2k test rows. Replaces the 101,388 figure in D-023.~~
- **Per-run outputs:** each notebook run writes `runs/<timestamp>/` (git-ignored): figures, `lr_cv_results.csv`,
  `rf_cv_results.csv`, `test_results.csv` and `settings.json` (settings, best parameters, CV AUC, forest search
  time). Purpose: compare runs without relying on the notebook's saved outputs. An earlier unlabelled
  `confusion_matrices.png` is in `runs/earlier_run_unlabelled/`.
- **Evidence for D-017 ("runs poorly"):** your full random forest search (20 draws, 5 folds) took about 13 minutes.
  A single forest fit took about 4 seconds in my smoke test. Concern: a marker re-running the notebook.
  ~~Still open: HistGradientBoostingClassifier instead (not in the module, would need explaining), or keep the forest
  and make the notebook cheap to verify (for example a switch that reuses the recorded best settings).~~ Settled in D-025.

## D-025 RERUN_SEARCH switch, recorded best settings in the notebook (Confirmed, 2026-12-15)

> **Partly superseded by D-026:** the logistic regression branch and `LR_BEST` are gone. `RF_BEST` is filled in (D-030).

- **Decision:** keep the random forest (no HistGradientBoosting for now) and add `RERUN_SEARCH` to the notebook.
  `True` runs the full searches, `False` fits ~~each model~~ the forest once with ~~`LR_BEST` and~~ `RF_BEST`, hard-coded in the
  settings cell, so they travel with the `.ipynb`.
- ~~**Status of the values:** `LR_BEST` and `RF_BEST` are **placeholders**. After a full run, copy the best settings
  from `runs/<timestamp>/settings.json`, then set `RERUN_SEARCH = False`. The switch is currently `True`.~~ Done, see D-030.
- **What `False` does not reproduce:** the CV tables. That evidence comes from your own full run (files in
  `runs/`, saved notebook outputs, or the report). Flag this in the report (see `REPORT_PROMPTS.md`).
- **Tested:** both modes ran end to end with a reduced search (the `False` mode in about 40 seconds).
- **Open:** whether to include `data_work/working_sample.csv` in git and the submission. It is now 24 MB, small enough.
  Currently git-ignored.

## D-026 Forest grid without unlimited depth; logistic regression always searches (Confirmed, 2026-12-15)
- **Changed:** `max_depth` options are now 6, 10, 15, 20 (`None` removed). `LR_BEST` and the `RERUN_SEARCH` branch for
  logistic regression are gone: its small grid always runs (about 15 seconds extra in a reduced test). `RERUN_SEARCH`
  and `RF_BEST` now apply to the forest only. Updates D-021 and D-025.
- **Evidence from the full run `runs/20261215_202245` (grid with `None`, 20 draws, 5 folds, forest search 772 s):**
  - Best forest: `max_depth=None`, `min_samples_leaf=20`, `max_features=sqrt`, CV AUC 0.6782, train AUC 0.80.
    `None` appeared in only one of the 20 draws. The next best (depth 15, leaf 50, 0.3) scored 0.6773, within one
    CV standard deviation (about 0.002), so they are tied.
  - Leaf size mattered more than depth: all `min_samples_leaf=1` forests had train AUC of about 0.99 to 1.00 and
    CV AUC 0.665 to 0.673 (memorising), while leaf 20 to 50 gave train AUC 0.75 to 0.83.
  - Spread across all 20 draws: CV AUC 0.6645 to 0.6782.
  - Logistic regression `C` made almost no difference (CV AUC 0.6809 to 0.6815 across C = 0.01 to 10), best C = 0.1.
- **Test set, one evaluation each (`test_results.csv`):** logistic regression accuracy 0.658, precision 0.670, recall
  0.844, F1 0.747, ROC-AUC 0.686. Random forest accuracy 0.656, precision 0.667, recall 0.847, F1 0.746, ROC-AUC 0.684.
  Majority baseline accuracy 0.5985. The two models are effectively level, and the baseline F1 is about 0.75 (D-023),
  so F1 gives little separation here.
- ~~**Consequence:** the CV table for the report should come from a run with the final grid. The recorded run used the
  old grid, so a rerun is needed (or accept it as a documented earlier run). `RF_BEST` is still a placeholder.~~ Done, see D-030.
- **Data note (minor):** 17 `Best3SquatKg` and 42 `Best3BenchKg` rows are negative (all attempts failed; the value is
  the lowest failed attempt). Most all-fail rows are NaN instead. This is 0.02% to 0.04% of rows, so it has little
  effect, but it explains the negative minimums in the descriptive statistics. No action taken yet.

## D-027 Drop Month (Confirmed, 2026-12-15)
- **Decision:** `Month` is removed, so `Date` is dropped entirely. Supersedes the "keep Month" part of D-022.
  25 predictors now (21 numeric, 4 categorical: Sex, Equipment, Country, Tested).
- **Why:** you chose to scrap it. For reference, D-022 noted a weak month pattern (fail rate 36.6% in Jan to 42.5% in
  Sep) and a larger meet-to-meet spread, and that one partial year cannot separate a seasonal effect from a one-off.
- ~~**Note:** the saved outputs in the notebook and `runs/20261215_202245` were produced with Month. A rerun is planned
  (see D-026), so the report's numbers should come from that run.~~ Rerun done, see D-030.

## D-028 Outliers: remove implausible rows; fences by sex; leave Best3 alone (Confirmed, 2026-12-15)
- **Removed (notebook B3):** rows with `Age` under 10, `BodyweightKg` under 30, or any attempt weight under 20 kg.
  172 rows (0.17%): 122 by age, 35 by bodyweight, 106 by attempt weight (overlapping, 63 of the 122 young rows are
  also caught by weight or bodyweight). Their made share was 0.78 against 0.60 overall. The bench under 20 kg group
  is the largest and most debatable (105 rows, could be children's or beginner lifts), so adjust the rule if you
  disagree. Rows after all cuts: 100,804 (replaces 100,976). About 80.6k train and 20.2k test.
- **Kept:** the high-end extremes (heavy, strong and older lifters), which look valid and carry signal. Made share in
  rows flagged by the pooled IQR rule: older lifters 0.70, the heaviest attempts 0.18 to 0.21 (deadlifts), against
  0.60 overall. Max values (545 kg squat, 512.5 kg deadlift, 267 kg bodyweight) are plausible for elite lifters,
  though individual rows are not verified.
- **Fences by sex:** B2 now reports IQR counts within M and F (Mx too few rows). Pooled fences hid the men's low
  tail and the different spread for women. Boxplots by sex are saved as `b2_outlier_boxplots_by_sex.png`.
- **Not touched:** negative `Best3SquatKg` and `Best3BenchKg` (20 and 50 rows before the cuts). The OPL README says:
  "Rarely may be negative: that is used by some federations to report the lowest weight the lifter attempted and
  failed." So it is documented behaviour, not an error. Left as is.
- **Not applied:** capping extreme values for logistic regression (winsorising). The models already perform alike,
  so you may only mention it as an option in the report.

## D-029 Housekeeping (2026-12-15)
- **Data file:** `data_work/working_sample.csv` (24 MB) stays git-ignored (reopened in D-030). You had no strong view either way. The brief
  asks for "all files required to reproduce the project", so the report should say how to rebuild it (download the
  raw zip from the Part B link, run `scripts/01_build_working_sample.py`). Revisit if you would rather include it.
- **Done:** `requirements.txt` (D-013) now exists. Open questions 1 to 3 are resolved (D-014, D-015, D-017).
- ~~**Still to do (yours):** run the notebook in full, then fill `RF_BEST` and set `RERUN_SEARCH = False` (D-025, D-026).
  The earlier run results predate D-027 and D-028, so do not cite them.~~ Rerun and `RF_BEST` done (D-030). `RERUN_SEARCH` is still `True` as saved.
- ~~**Entries still marked Provisional:** D-017 to D-028. They reflect your choices as I understood them, so read them
  once and say if any are wrong.~~ Confirmed in D-030.
- **Current row count:** 110,977 in the working sample, 100,804 after the notebook cuts (duplicates, Age, equipment,
  implausible rows). About 80.6k train and 20.2k test.

## D-030 Final run, confirmations and cleanup (Confirmed, 2026-12-17)
- **Confirmed:** D-017 to D-028 as written (you said the rest looked good). Statuses changed from Provisional to
  Confirmed. D-005, D-006 and D-015 are struck through as superseded. Partial supersessions are noted at the top of
  D-010, D-012, D-016 and D-020 to D-027.
- **Final run, `runs/20261215_215104`:** 100,804 rows, 25 predictors, 80,642 train and 20,162 test rows, depth options
  6, 10, 15, 20, forest search 559.8 s (20 draws, 5 folds). Best forest: `max_depth=15`, `min_samples_leaf=20`,
  `max_features=sqrt`, CV AUC 0.6794 (train AUC 0.781). These are now `RF_BEST` in the notebook. Logistic regression
  CV AUC 0.6816 (best C = 0.1).
- **Test set (one evaluation each):** logistic regression accuracy 0.6552, precision 0.6674, recall 0.8443, F1 0.7455,
  ROC-AUC 0.6848. Random forest accuracy 0.6495, precision 0.6638, recall 0.8392, F1 0.7412, ROC-AUC 0.6821.
  Majority baseline accuracy 0.5982. The logistic regression is slightly ahead on every metric here.
  These replace the figures in D-026, which came from an older grid and dataset.
- **Notebook cleanup:** removed the code that kept the logistic regression best parameters and CV AUC (`lr_best_params`,
  `lr_cv_auc`, and their entries in `settings.json`; the grid search itself and its CV table remain). Removed direct
  decision references (D-numbers, `DECISIONS.md`) and rewrote the headings and comments as plain explanations.
  `RERUN_SEARCH` is still `True` as you saved it.
- **Build script:** checked. Rebuilding from the raw CSV in a scratch folder gives a file with the identical SHA-256
  (`bf346c69...`) to `data_work/working_sample.csv`: 110,977 rows x 35 columns, 2026-01-02 to 2026-11-22. This is the
  file the notebook loads. The notebook makes the remaining cuts (duplicates, blank Age, equipment, implausible rows)
  to reach 100,804 rows. Script comments no longer refer to the decision log. The code is unchanged.
- ~~**Open:** whether to put the data file in git for the marker. Options: the 24 MB CSV, or a 5 MB `.csv.gz`, which
  `pandas.read_csv` reads directly. Committing it is hard to undo, so it waits for your call.~~ Settled in D-031.

## D-031 Working sample is committed as a gzip file (Confirmed, 2026-12-17)
- **Decision:** the build script now writes `data_work/working_sample.csv.gz` (4.99 MB), which is committed to git so
  the marker can run the notebook without the 834 MB raw file. The notebook reads it with `pandas.read_csv`.
  Supersedes the "git-ignored" parts of D-020, D-025 and D-029.
- **Checks:** content is identical to the earlier plain CSV (110,977 rows x 35 columns, `DataFrame.equals` is true).
  The build is repeatable byte for byte (gzip timestamp fixed): SHA-256 starts `d2a9e74cbf340...` on two builds.
- **Files:** the old plain CSV moved to `_archive/working_sample_2026_110977rows.csv` (git-ignored). The `.gitignore`
  still ignores a plain `data_work/working_sample.csv`.
- **Privacy:** names are replaced by random integers (D-009). The file still has `MeetName`, `Country` and similar
  columns, as in the public OpenPowerlifting data.

## D-032 Engineered feature: third-to-second deadlift ratio (Confirmed, 2026-12-17)
- **Decision:** add `D3_D2_ratio = Deadlift3_abs / Deadlift2_abs` to the numeric features in the notebook (26 predictors:
  22 numeric, 4 categorical). It is computed row by row from weights known before the third attempt, so no leakage.
  It never goes below 1.000 (the bar cannot be lowered), median 1.046, maximum 3.567, no infinite values.
- **Evidence (training part only, grouped 5-fold CV, same folds for each variant, test set not used):**

  | Variant | Logistic regression AUC | Random forest AUC |
  |---|---|---|
  | Baseline, 25 features | 0.6816 | 0.6794 |
  | + jump ratio | 0.6816 | 0.6842 |
  | + pull to squat (D3 / best squat) | 0.6819 | 0.6799 |
  | + misses so far (failed earlier attempts, 0 to 8) | 0.6816 | 0.6800 |
  | + all three | 0.6819 | 0.6845 |

  The jump ratio improved the forest by +0.0048 in all 5 folds and did nothing for logistic regression (its raw D2
  and D3 weights already carry the information). The other two gave under +0.001 and were not adopted. All were
  tried with the baseline-tuned settings (logistic regression `C=0.1`, forest `RF_BEST`), without retuning.
- **Consequences:** `RF_BEST` and the saved notebook outputs predate this feature, so a rerun of the search is needed
  before citing final numbers. With the ratio the forest led slightly in CV (0.6842 vs 0.6816), while on the test set
  logistic regression led in the earlier run (D-030). Gaps this small can flip, so the model comparison needs care.
- **For the report:** the pull-to-squat ratio and misses-so-far features were tried and gave no meaningful gain.
  The check script was a throwaway outside the project, so the comparison table is not reproducible from the repo
  unless it is rebuilt in the notebook.

## D-033 Timing cell removed (Confirmed, 2026-12-17)
- **Decision:** the notebook's "time one forest fit" cell is removed. Its only other job was defining `rf_pipe`, which now
  sits at the top of the Model 2 cell. The throwaway fit it did is gone. The search time is still recorded in
  `settings.json` (`rf_search_seconds`) when the search runs. This closes the "runs poorly" threshold left open in D-017.
- **Tested:** both `RERUN_SEARCH` modes ran end to end with a reduced search.

---

## Evidence log (numbers I've actually computed)
| Fact | Value | Source script |
|---|---|---|
| Raw rows / columns | 4,079,444 / 42 | `scripts/profile_opl.py` |
| Exact duplicate rows (raw) | 4,247 | `scripts/profile_opl.py` |
| Full-power rows with D3 present | 1,252,300 (about 43% of SBD) | `scripts/profile_opl.py` |
| Full-power rows with D1, D2, D3 | 1,250,050 | `scripts/profile_d3.py` |
| Third deadlift failed (all years) | 40.5% (506,129 of 1,252,300) | `scripts/profile_opl.py` |
| Fail rate after failed vs made D2 | 63.6% vs 37.2% | `scripts/profile_d3.py` |
| Fail rate M / F / Mx | 43.1% / 35.0% / 24.7% (Mx n=158) | `scripts/profile_d3.py` |
| Fail rate Raw vs Single-ply | 37.9% vs 50.9% | `scripts/profile_d3.py` |
| Rows after filter (SBD, 3 attempts, 2015+) | 1,078,914 | `scripts/01_build_working_sample.py` |
| Distinct lifters in filtered data | 381,002 | `scripts/01_build_working_sample.py` |
| Working sample (superseded, archived) | 150,000 x 35, fail share 39.08% |
| Working sample (current, D-020) | 110,977 x 35, fail share 39.92%. 100,804 rows after notebook cuts (D-028) | `scripts/01_build_working_sample.py` |

All of these are single-pass descriptive figures, not model results.

## Open questions
1. ~~Lecturer: is subsampling a large public dataset acceptable? (D-006)~~
2. ~~Confirm the target (D-003), the 2015 cut-off (D-005) and the sample size (D-006).~~
3. ~~Does the module have a minimum or expected number of models or evaluation methods beyond the brief?~~ Closed 2026-12-15: two models.
4. Update (2026-12-15): items 1 and 2 are resolved by D-014 and D-015.
