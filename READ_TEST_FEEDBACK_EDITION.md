# Group D — Feedback-led Local Test Build (December 1)

This build responds to screenshots from local Tests A–D.

## Changes made
- Moved relationship selection, simulation and Restore buttons into the *Before / after simulation* tab, immediately above the comparison.
- Simulation status now distinguishes **no loss in modeled account-target reachability** from **reduced reachability**. Identical graphs can be the correct result when a removed record is redundant or another path remains.
- Reachability matrix defaults to **Selected investigation accounts**. Use the radio control to switch to a *broader comparison sample* of accounts, including unrelated or unreachable cases.
- The Graph layout dropdown is clearly marked as applying to **Attack paths only**, and is disabled for other visualization modes.
- A mode explanation next to the visualization selector states the analytical question, which inputs affect the view, and which inputs do not.

## What did NOT change
- Core graph engine, route calculations, and synthetic data.
- Dataset import method: a local launcher is still used to validate and choose source data before startup. **There is no in-browser JSON upload yet.** That requires a separately tested dataset-switching architecture so that all Dash callbacks safely share the new graph.
- Alternatives (Sunburst and Parallel Coordinates) remain available from the alternatives generator.

## Local test steps
1. Stop the previously running server (Ctrl+C) to avoid seeing the old UI.
2. Extract this ZIP into a **new** folder and open PowerShell in `SOC_BloodHound_Dash`.
3. Run `py -3.13 data_source_launcher.py` if dependencies are already installed in that Python interpreter. Or run `START_WINDOWS.bat` for self-contained environment setup.
4. Choose `1` for sample data, confirm `y`, open `http://127.0.0.1:8050`.
5. Test the Attack-path network with 2–3 starting accounts and a privileged target.
6. Open Reachability matrix. Toggle *Selected investigation accounts* and *Broader comparison sample*. Click a teal cell and confirm linked selection.
7. Open Before / after simulation. The relationship selector and Simulate/Restore buttons should be beside the graphs. Select a relevant path record, run removal, read the outcome message, compare the Before and After table. A result with unchanged paths is valid, not a forced visual difference.
8. Try the Visualization mode selector on the network tab and read the explanation for each mode. See that Graph layout is disabled outside Attack paths.
9. Run `py -3.13 -m unittest discover -s tests -v` (or `TEST_WINDOWS.bat`).

## Known limitations
- The AD hierarchy is an independent containment tree based on explicit `ContainedBy` relationships. It is not a privilege route; selected accounts do not filter it.
- Target-centered radial shows upstream objects around the selected target, regardless of which accounts are selected for path comparison.
- Exploration network starts from the first selected account and uses an undirected neighborhood to choose candidates while preserving the edge arrows.
- Label collisions and very wide/many-node arrangements can still occur in the hierarchy and exploration modes. They are not intended as core paths for the final demonstration.
- Paths express simplified graph reachability, not proof that every permission can be exploited.
- Browser runtime has not been verified in this build environment because Dash is not installed here; the user must browser-test this build on Windows.
