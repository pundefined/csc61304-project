# Report prompts (PDF)

Kept out of the notebook on purpose. Prompts come from the brief (`CSC61304-Final Assessment Sept 2026.docx`).
These are things to cover, not text to copy. Due **19 Dec 2026, 11:59 pm**. Max 30 pages excluding References and
Appendices, Times New Roman 12, 1.5 spacing, PDF, APA references. Be specific to this dataset (the brief warns that
generic answers get limited marks).

## Part B: dataset and preparation (15)
- **B1 Overview (5):** source, number of records, features, data types, target. Dataset **source link goes here**
  (`DATA_SOURCE.md`). Justify the minimums: 10,000 records, 10 predictors, real-world, public, suitable for ML.
- **B2 Quality (5):** missing values, duplicates, outliers, class imbalance, and what each means for modelling.
- **B3 Preparation (5):** cleaning, encoding, feature engineering, feature selection, each justified
  (D-007, D-008, D-018, D-019). Before/after row counts.
  Outliers: kept valid extremes, removed implausible rows (D-028). Consider mentioning capping extreme values for
  logistic regression as an option you did not need. Negative `Best3` values are documented OPL behaviour (README).

## Part C: EDA (15)
- **C1 Descriptive statistics (2).** **C2 Visuals (6):** histograms, boxplots, correlation heatmap, class
  distribution, scatter plots. **C3 Insight (7):** interpret patterns and relationships and the challenges for
  modelling, not charts alone.

## Part D: models (20)
- **D1 Development (5):** training process, hyperparameters, configuration (D-012, D-017, D-021). The CV results
  table and train vs validation AUC gap are useful evidence.
- **D2 Evaluation (5):** metrics against the 'always made' baseline (about 60% accuracy), confusion matrix,
  calibration (D-011). How to explain ROC-AUC is your call, the module doesn't cover it.
- **D3 Comparison (5):** strengths, weaknesses, suitability for deployment.
- **D4 Recommendation (5):** justify beyond accuracy: explainability, compute, scalability, practicality.

## Part A, E, F, G, Conclusion
- **A (10):** background, stakeholders, business objective vs ML objective.
- **E (20):** architecture diagram with users, data sources, storage, preprocessing, ML component, prediction
  service, UI and feedback mechanism, then description, data flow and justification (failure points, risks,
  mitigation).
- **F (10):** Scenario 1 scalability (10k to 1M records/day), Scenario 2 degradation six months after deployment
  (causes, monitoring, corrective actions, discussion only), Scenario 3 explainability vs accuracy.
- **G (10):** bias and fairness, privacy (D-009), human oversight, final "I would / would not recommend..."
  statement supported by your findings.
- **Conclusion (5):** process, challenges, limitations, future improvements.

## Reproducibility note (flag explicitly, probably under D1 or the notebook description)
- The notebook has a `RERUN_SEARCH` switch. `False` fits each model once with the recorded best settings (seconds).
  `True` runs the full searches (the forest search took about 13 minutes on your machine).
- Say that the full search was run once to choose the recorded settings, and where the CV evidence is (report
  tables, saved notebook outputs, or both).
- Mention the fixed seed (42) and pinned library versions (`requirements.txt`), and that `data_work/working_sample.csv.gz`
  is built by `scripts/01_build_working_sample.py` from the raw file (source link in Part B).

## Appendices
- **A: evidence of implementation:** screenshots of preprocessing, model training, evaluation results, confusion
  matrix.
- **B: AI usage declaration:** tool, purpose, verification performed. Draft table in `AI_USAGE_LOG.md`. The
  "Verification performed" column is yours to fill.
