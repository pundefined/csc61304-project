# AI usage log (feeds Appendix B: AI Usage Declaration)

Appendix B needs: AI tool used / purpose / verification performed. Keep entries factual and add a row
every session. "Verification performed" is filled in by George only, with checks he has done himself.
It is left blank by the assistant. "Still to verify" lists suggested checks and caveats.

**Tool:** Claude Code (Anthropic), model claude-sonnet-5-5

## Session 1 - 2026-12-01

| #   | Purpose                                                                          | What it produced                                                     | Verification performed                     | Still to verify (by you)                                                                                                 |
| --- | -------------------------------------------------------------------------------- | -------------------------------------------------------------------- | ------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------ |
| 1   | Read the assignment brief and explain what the dataset requirements imply        | Summary of requirements and what makes a good dataset                | Re-read brief and compared against summary |                                                                                                                          |
| 2   | Download OpenPowerlifting and profile it                                         | `DATA_SOURCE.md`, `scripts/profile_opl.py`                           |                                            | Re-run `scripts/profile_opl.py` and check the numbers in `DECISIONS.md` match                                            |
| 3   | Profile the third-deadlift target and breakdowns                                 | `scripts/profile_d3.py` and the figures in `DECISIONS.md`            |                                            | Re-run and spot-check a few groups with your own pandas code. Figures are single-pass descriptive rates                  |
| 4   | Suggest approach: target, leakage, split, metrics, ethics angles                 | Design ideas recorded in `DECISIONS.md`                              |                                            | Decide which ideas you adopt and check each against your lecture notes. Expectations about model scores are not measured |
| 5   | Write the working-sample build script following the style of the practical files | `scripts/01_build_working_sample.py`, `data_work/working_sample.csv` |                                            | Read the script line by line so you can explain it, and re-run it                                                        |
| 6   | Create and maintain decision and AI usage logs                                   | `DECISIONS.md`, `AI_USAGE_LOG.md`                                    |                                            | Check the decisions reflect what you actually chose                                                                      |

## Session 2 - 2026-12-15

| #   | Purpose                                                              | What it produced                                                                  | Verification performed | Still to verify (by you)                                                        |
| --- | -------------------------------------------------------------------- | --------------------------------------------------------------------------------- | ---------------------- | ------------------------------------------------------------------------------- |
| 7   | Record confirmed decisions and remove subsampling from the build script | D-014 and D-015 in `DECISIONS.md`, edited `scripts/01_build_working_sample.py`, rebuilt `data_work/working_sample.csv` (1,078,914 rows), old sample in `_archive/` |                        | Re-run the script, check the row count and the 39.01% fail share yourself       |
| 8   | Create `requirements.txt` and a skeleton notebook following the report structure | `requirements.txt`, `CSC61304_analysis.ipynb` (structure, settings, mechanical code, `TODO` markers for analysis and interpretation). Code smoke-tested by the assistant with a reduced search |                        | Read every cell so you can explain it, run it in full yourself, and check the `TODO` items. Skeleton numbers from the smoke test are not results |
| 9   | Revise the notebook as decisions were made: positive class, duplicates, equipment rows, per-run output folder, `RERUN_SEARCH` switch, feature drops, outlier step | Edits to `CSC61304_analysis.ipynb` (smoke-tested by the assistant with a reduced search), decisions D-014 to D-028 in `DECISIONS.md`, `REPORT_PROMPTS.md` |                        | Read every changed cell, run the full notebook yourself, and check each D-number matches what you actually chose |
| 10  | Explain concepts and read results: gradient boosting, ROC-AUC, IQR rule; summarise your saved run; outlier counts and plots | Explanations in chat, plots and counts in `runs/outlier_look/` (git-ignored, from a throwaway script), summary of results in D-026 and D-028 |                        | Check explanations against your lecture notes and other sources (they came from the assistant's general knowledge, not module material), and recompute any numbers you cite |

## Draft wording for Appendix B (edit to match what you actually do)
> **AI tool used:** Claude Code (claude-sonnet-5-5).
> **Purpose:** dataset discovery, exploratory profiling scripts, code scaffolding in the style of the module
> practicals, and logging of decisions. Report text, interpretation and final conclusions are my own.
> **Verification performed:** [fill in from the column above, using only checks you have really done.]
