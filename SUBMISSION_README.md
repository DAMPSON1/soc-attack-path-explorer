# Final project submission — Identity Relationship and Attack Path Explorer

**Course:** IFSC 54503 / 44503 Information Visualization, Fall 2026
**Presenter and current project member:** Eric Amoah Dampson

## What the program does
The program visualizes **why** selected accounts have modeled permission paths to high-value Active Directory targets. It links a focused attack-path network, an account-target reachability matrix, and a before/after multi-record removal simulation. The diagrams support investigation, comparison and permission-review decisions.

## Run the final application (Windows)
1. Extract the whole submission ZIP; do not run individual files from the archive.
2. Install Python **3.13** from https://www.python.org/downloads/ and include the Windows `py` launcher.
3. Double-click **START_WINDOWS.bat** from the extracted project folder. The first run installs Python dependencies. Leave its console open while using the application.
4. Open **http://127.0.0.1:8050** in Chrome or Edge.
5. Use the bundled *BloodHound* dataset (loaded automatically), or open **Data Source** in the app to upload a compatible JSON/BloodHound ZIP. For a small alternate example, import `import_examples/generic_company_demo.json`.
6. Stop the program with **Ctrl+C** in the console.

## Run on macOS or Linux
From an extracted project folder with Python 3.13 and `pip` installed:

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:8050**; press Ctrl+C to exit. Run `python alternatives.py` in the same environment if you need to regenerate the alternative HTMLs.

## Run the evaluated alternatives (Windows)
With the app's Python environment installed, double-click **GENERATE_ALTERNATIVES_WINDOWS.bat**, then open:
- `alternative_outputs/parallel_coordinates.html`
- `alternative_outputs/sunburst.html`

The two alternative HTML files are **also included in the submission package**, generated from the same bundled BloodHound dataset. They are standalone alternative visualizations.

## Quick demonstration
1. Choose **All domains**, one or more high-value targets, and up to five accounts.
2. **Attack-path network:** follow arrows and hover edges to inspect relationship records.
3. **Reachability matrix:** review account-to-target reachability and click a reachable cell to open its network path.
4. **Before / after simulation:** choose one or more relationship records, select **Simulate removal**, inspect the changed connection and surviving routes, then **Restore**.

A single removed record might leave the source-to-target connection intact if other permissions still support it. The amber dotted line indicates retained connection support; red dashed indicates a removed connection. The marked blue route shows a surviving path, when one exists. Hover reveals remaining permission types and a concise qualitative exposure interpretation.

## Verification
- Run **TEST_WINDOWS.bat** (or `python -m pytest -q`) to exercise the graph and visualization tests.
- The included tests can be run locally before grading.
- Simulation compares the original graph with the graph after selected records are excluded.

## Files to submit in Blackboard
1. **Identity_Relationship_and_Attack_Path_Explorer_Final_Source.zip** — source code, BloodHound data, alternative visualization code and HTML, setup scripts and instructions (this archive).
2. Final PowerPoint **.pptx** file.
3. Actual recorded **.mp4** or accepted video file with a running demonstration of the application and slides; include the presenter's face for at least one minute.

Links to GitHub or the hosted demo are **supplementary only**; they do not replace the ZIP and video files on Blackboard. Keep the web demo available through the grading period if linked.

## Technical structure
- `app.py`: Dash interface and linked interactions.
- `data_engine.py`: graph construction, reachability, paths and simulated record removal.
- `simulation_views.py`: aligned before/after diagrams.
- `visual_modes.py`: alternative network layouts.
- `alternatives.py`: parallel coordinates and Sunburst generation.
- `ad_sampledata.zip`: bundled BloodHound source data.
- `data_import.py`: alternate dataset validation/import.
- `tests/`: regression and integration checks.

**Project selection rationale:** a focused node-link diagram explains the permission sequence, the matrix compares reachability across accounts and targets, and before/after diagrams show the structural result of an excluded record. Parallel coordinates compare account attributes but cannot show permission sequence; the Sunburst shows directory containment, not privilege traversal.

## Presentation demonstration
Use the bundled BloodHound dataset. All domains; target DOMAIN ADMINS@GHOST.CORP. Select ALICE@PHANTOM.CORP, BM@WRAITH.CORP, BH@GHOST.CORP and BOB@PHANTOM.CORP. Their shortest hops are 4, 5, 1 and no route respectively. Choose Target-centered exploration within the network, select User and vary hops from 1 to 4. Add DOMAIN ADMINS@PHANTOM.CORP as a second target to compare reachability. See PRESENTATION_WALKTHROUGH.md for exact record IDs and expected results.

Hosted demonstration: https://identity-relationship-attack-path.onrender.com/ (supplementary). Local execution uses the same bundled data.
