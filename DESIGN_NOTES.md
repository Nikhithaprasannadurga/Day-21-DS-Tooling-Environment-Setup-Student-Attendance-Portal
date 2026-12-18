# Design notes
- Configuration externalized in `config/settings.json`.
- Data generation, validation, analysis and orchestration separated.
- NumPy seeded generator makes runs reproducible.
- pandas produces student and daily summaries; SciPy computes descriptive statistics; scikit-learn standardizes student features.
- Benchmark reports median over configured repeated in-memory runs, excluding installation and disk writes.
