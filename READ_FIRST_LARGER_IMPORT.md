# Larger BloodHound JSON ZIP import — local review

This version increases import limits to allow larger BloodHound archives whose compressed upload is small but whose JSON files decompress to tens of megabytes.

Limits: uploaded ZIP <= 25 MiB; single expanded JSON <= 64 MiB; total expanded contents <= 160 MiB; relationship entries <= 750,000; object count <= 50,000.

These are capacity limits, not a guarantee that every BloodHound version or relationship type is fully understood. Input validation, archive path checks, and format checks remain enabled.

## Run
1. Extract to a new folder. Do not copy your organization's ZIP into the submission package.
2. From SOC_BloodHound_Dash, run `py -3.13 app.py` with the dependencies installed.
3. Open http://127.0.0.1:8050, use Data Source > Choose a file, select the BloodHound ZIP, then Load validated dataset.
4. Examine objects, relationships, available users/targets and whether the charts remain responsive.
5. Test with the bundled synthetic data for the professor. Keep real Active Directory exports local and out of public hosting and Blackboard.

## Validation performed
Python archive inspection and directed-graph parsing completed on a separate supplied larger archive: about 19,266 source objects, 494,699 relationship-bearing entries, 495,547 parsed edge records, and 343,420 distinct traversable directed pairs. No real source ZIP data is included in this package.

The full Dash UI with the larger dataset must still be tested on the user's Windows computer. It may consume substantial memory or run slowly. This project uses a subset of BloodHound relationships and does not guarantee complete attack-path semantics.
