# Group D — SOC Attack Path Explorer: Browser Data Source + Clearer Evaluation

## Start on your Windows laptop
1. Close your previous server with Ctrl+C. The old running server will NOT pick up this new code.
2. Extract this ZIP into a new directory and enter `SOC_BloodHound_Dash`.
3. From PowerShell run `py -3.13 app.py` if Python 3.13 libraries are already installed. Alternatively, `START_WINDOWS.bat` starts with a checked environment and then launches the browser-based application.
4. Open http://127.0.0.1:8050 in the SAME computer browser.
5. In the dashboard, click **Data Source** near the top; choose JSON or BloodHound ZIP, read validation and confirm **Load validated dataset**. **Restore sample** reverts the synthetic example. No command-line menu is required.
6. `START_WINDOWS.bat` now runs `app.py` directly: no terminal dataset-choice menu.

## What changed after your screenshot feedback
- The **Before / after simulation** tab places the relationship selector and both action buttons immediately above the two graphs.
- The top-right metric is **Selected accounts → target**, not a global risk score. If you swap five reachable accounts for five other reachable accounts, it can legitimately remain 5/5.
- A new selection summary in the matrix lists each selected account's shortest number of modeled hops (or not reachable). The matrix cells show shortest hops, and empty cells mean no route.
- In the simulation view, removed-record callouts distinguish a truly removed pair from a record removal when another relationship still preserves connectivity.
- The Data Source UI accepts one local .json or .zip at a time, validates it, previews counts and requires confirmation. On the public cloud demo, uploads are disabled.

## Review checklist — send screenshots
A. Sample dataset: choose 2 different starting accounts, one target. Screenshot top metric AND network.
B. Reachability: open matrix, show selected-account mode and per-account hop summary. Change one account or the target and send second screenshot.
C. Simulation: select a relationship on the displayed paths in simulation tab; simulate. Screenshot controls + before/after graph + result table together. If nothing changes, send the selected record number.
D. Import: open Data Source, select `import_examples/generic_company_demo.json`, confirm, screenshot preview and refreshed dashboard; switch back to sample.
E. Invalid import: select `import_examples/invalid_missing_object.json`, confirm it is REJECTED before activation.
F. Run `py -3.13 -m pytest -q` to repeat automated graph/import tests (pytest must be installed).

## Known limits and cautions
- The 27 passing Python tests do not prove the entire Dash browser UI. Verify in Windows browser as above.
- The modeled paths indicate directed graph reachability, not exploit confirmation or a validated security risk probability.
- Graphical hierarchy and exploration remain broad structural views; they are not automatically scoped to all selected starting accounts.
- Do not upload real company directory data to the hosted/public demo. Local-only and purposefully small sample data are recommended during evaluation.
- This is a test candidate, not yet the final Blackboard submission. Submitted source, dependencies, actual data, alternatives, slides and video are still required.
