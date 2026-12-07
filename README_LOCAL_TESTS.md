# Local installation, verification, and final submission checklist

**Solo presenter:** Eric Amoah Dampson — IFSC 54503 Information Visualization.

## A. Run the final project
1. Extract the entire ZIP into a normal local directory.
2. Install Python 3.13 with its Windows `py` launcher.
3. Double-click `START_WINDOWS.bat`; leave the console open. The first run installs dependencies into `.venv`.
4. In a browser, open `http://127.0.0.1:8050`.
5. The synthetic sample is loaded automatically. Use the in-app **Data Source** panel to switch between the bundled sample and compatible imported JSON/BloodHound ZIP.
6. To stop, press Ctrl+C in the console.

## B. Test the final UI
- [ ] Confirm that selecting a domain, target and up to five accounts updates the **Attack-path network**.
- [ ] Hover a node: verify full object identity/domain; hover a connection: verify permissions and record IDs.
- [ ] Check that duplicate account names show a domain subtitle where needed.
- [ ] Open the **Reachability matrix** and click a reachable cell: it should focus the associated account/target in the network.
- [ ] Open **Before / after simulation**, choose one or more **On path** relationship records and click **Simulate removal**.
- [ ] Confirm that the changed record is marked, the diagrams share node positions, and one surviving path is visually emphasized.
- [ ] A red dashed connection indicates that its modeled link was removed; amber dotted means the link is still supported by remaining records. Hover for exact records and qualitative capability impact.
- [ ] Confirm the small result strip summarizes the selected reachability effect; the detailed per-account table is under **Investigation details** rather than four repeated cards.
- [ ] Click **Restore**; confirm original graph/reachability and simulation controls reset correctly.
- [ ] Run on a standard laptop browser, not only a phone screen. Check responsive layout, labels and hover overlays at presentation resolution.

## C. Validate generic JSON import
1. In the app's **Data Source** panel, import `import_examples/generic_company_demo.json`.
2. Check the preview and load the file.
3. Select Alice and `DOMAIN ADMINS@EXAMPLE.LOCAL`: the modeled path is Alice → HELPDESK → DOMAIN ADMINS.
4. Select Bob: direct membership path to DOMAIN ADMINS.
5. Select Carol: no modeled route to DOMAIN ADMINS in the example.
6. Simulate removing HELPDESK → DOMAIN ADMINS: Alice loses reachability; Bob retains his separate route.
7. Restore the graph and confirm Alice regains her path.
8. Return to the synthetic sample via **Use Sample Dataset**.

## D. Verify alternative visualizations
- [ ] Run `GENERATE_ALTERNATIVES_WINDOWS.bat` once dependencies are installed.
- [ ] Open `alternative_outputs/parallel_coordinates.html` and `alternative_outputs/sunburst.html`.
- [ ] Take **actual screenshots** of the alternatives for the presentation; mark them as alternatives, not the final dashboard.
- [ ] Document why the alternatives answer different tasks: multivariate comparison versus containment hierarchy versus directed permission-path explanation.

## E. Automated checks and evidence
- [ ] Run `TEST_WINDOWS.bat` (or `python -m pytest -q`).
- [ ] Keep the GitHub Actions packaging-check result showing tests and generation of both alternative HTMLs.
- [ ] Verify the submission ZIP contains `app.py`, `data_engine.py`, `simulation_views.py`, `alternatives.py`, `ad_sampledata.zip`, both generated HTMLs, the data import examples, and setup instructions.
- [ ] The final presentation/video must show an **actual running** interactive application, not screenshots alone.
- [ ] Keep total video duration **at or below 25 minutes**. Sole presenter appears on camera for **at least one minute**.
- [ ] Submit source + bundled data + alternatives + presentation slides + actual video files directly to Blackboard. Repository and website links are additional evidence only.
- [ ] If using the Render website, keep it running at least until grades are posted. A local ZIP must still work independently.

**Limit:** The modeled permissions and shortest paths support visual analysis, not a verified exploitation or risk-reduction percentage.

## Target-centered exploration
Select All domains and DOMAIN ADMINS@GHOST.CORP. In the network choose Target-centered exploration, filter User, and increase hops from 1 to 4. Verify matching user counts 4, 6, 20 and 21. Click Alice at 4 hops to highlight her route and add her to the investigation. Select DOMAIN ADMINS@PHANTOM.CORP as another target and verify the two matrix columns.
