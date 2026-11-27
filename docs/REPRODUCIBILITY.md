# Reproducibility

The default tests use synthetic inputs and require only Python 3.11's standard library. The intervention test additionally needs NumPy and is skipped when it is unavailable. They do not require dataset frames, checkpoints or tracker inference.

This code-only package does not include the dataset-derived summary records. `src/reproduce.py --help` describes its input and output options. To regenerate Table 1, supply compatible `population.csv`, `trajectory_summaries.csv`, `matched_summaries.csv`, `recovery_summaries.csv`, and `table1_reference.csv` separately. Their redistribution is unresolved; providing access to those inputs is not part of this release. For a separately obtained directory of those files, `CVIS_SUMMARY_DIR` enables the optional eight-row comparison in the test suite. Successful reproduction remains conditional on obtaining the inputs.

The optional `tools/verify_saved_records.py --help` describes a separate comparison against original research files and LasHeR annotations. It requires NumPy and locally accessible source artifacts; neither they nor dataset annotations are included. The previously performed checks cover 12 recorded captures, 2,712 decoded cells, saved frame predicates and two recovery timelines. They do not re-run inference or establish full-history recovery eligibility.

Full 960-trajectory inference reproduction is not provided or verified. Tracker source, checkpoints and dataset must be acquired independently under their own terms.
