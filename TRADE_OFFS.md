# Trade-offs
1. Synthetic data is repeatable but not representative of real student behaviour.
2. Late is counted as attended; confirm institutional policy before using this KPI.
3. In-memory pandas is suitable for 45k rows; larger history may need SQL aggregation/incremental processing.
4. StandardScaler demonstrates environment readiness; it is not a prediction model. Fit scalers only on training data in ML workflows.
5. This is a DS pipeline, not a deployed authenticated portal.
6. Real student data requires least privilege, encryption, audit logging, retention controls and policy compliance.
7. Runtime depends on machine, Python and dependency versions.
