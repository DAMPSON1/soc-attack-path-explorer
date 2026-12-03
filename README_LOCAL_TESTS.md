# Group D — Local Installation and Evaluation Checklist

Use this document to test the candidate before building the final report. Do not submit a company dataset or real account names to the instructor or to public hosting.

## 0. Prepare the laptop

1. Install **Python 3.13.x (64-bit)** with `py` launcher and `Add python.exe to PATH`. Earlier project testing used Python 3.13.15. A 3.13.x release should work with the pinned dependency ranges, subject to local test.
2. Extract the entire project ZIP to a local folder (for example, Documents\SOC_Project). Do not run files from inside ZIP preview.
3. Double-click `START_WINDOWS.bat` (internet is normally needed on first setup to install libraries).
4. Select `1` for the synthetic sample, confirm the preview, and type `y` to start.
5. Visit `http://127.0.0.1:8050` using Chrome or Edge. Keep the command window open.
6. Close the server with Ctrl+C before switching datasets.

**Important:** `localhost` is a local Dash server; it does not require external web hosting.

## 1. Test sample dataset

- [ ] Local launcher shows sample input summary and recognized targets.
- [ ] Dashboard opens with the title **SOC ATTACK PATH EXPLORER** and indicates **Bundled synthetic BloodHound sample**.
- [ ] Record baseline metrics: 1,718 source object records, 11,935 raw relationships, 5,581 traversable pairs (from the bundled sample); unique indexed objects differ from raw records.
- [ ] Select a high-value target and a starting account that has a displayed path. Record the selected IDs (synthetic only).
- [ ] Hover over nodes/edges to inspect descriptions; confirm arrow directions and step-by-step path.
- [ ] Change to AD hierarchy, target-centered radial and exploration layouts; record what each explains.

## 2. Reachability matrix and simulation

- [ ] Select the **Reachability matrix** tab. Verify rows and columns are labeled and colored cells are explained.
- [ ] Click a matrix cell; confirm it selects the account and target, switching to the attack-path network.
- [ ] Select the **Before / after simulation** tab, then choose a relationship record from the left panel.
- [ ] Click **Simulate removal**; inspect original and modified networks and their explanation table.
- [ ] Confirm a removed edge is not necessarily a lost route if another record or alternative path exists.
- [ ] Click **Restore** and confirm the original reachability returns.

## 3. Generic JSON test (no BloodHound needed)

- [ ] Stop the app using Ctrl+C. Run `START_WINDOWS.bat`, select **2**, then choose `import_examples\generic_company_demo.json`.
- [ ] The preview should report 8 objects and 12 relationship entries; three users and one privileged target.
- [ ] Confirm and open the dashboard. The subtitle should say **Local user-selected dataset**.
- [ ] Select Alice and `DOMAIN ADMINS@EXAMPLE.LOCAL`: Alice → HELPDESK → DOMAIN ADMINS, two directed hops.
- [ ] Select Bob: Bob has a direct group membership to DOMAIN ADMINS, one hop.
- [ ] Select Carol: no modeled path to DOMAIN ADMINS (but another connection exists to a computer).
- [ ] In hierarchy mode, verify the domain contains Engineering OU and its child objects.
- [ ] In the matrix, Alice and Bob should show reachable; Carol should not.
- [ ] Simulate removing HELPDESK → DOMAIN ADMINS: Alice should lose reachability; Bob should remain reachable.
- [ ] Restore and confirm Alice reaches the target again.

## 4. Negative test

- [ ] Stop the app. Select 2 and try `import_examples\invalid_missing_object.json`.
- [ ] Confirm the launcher **rejects** the file with a missing-reference error and does not start the dashboard.
- [ ] Start the application again with option 1 and verify the original sample is unchanged.

## 5. Test the evaluated alternatives

- [ ] Use `TEST_WINDOWS.bat` and verify all automated tests pass.
- [ ] Run `GENERATE_ALTERNATIVES_WINDOWS.bat` to regenerate `alternative_outputs\parallel_coordinates.html` and `sunburst.html` with the bundled sample.
- [ ] Open both HTML files in the browser. Check captions, labels and interactions. These are **alternatives**, not the primary investigation UI.
- [ ] Take clear screenshots of both for the evaluation slides.

## 6. Send these screenshots/results back for refinement

1. Startup launcher showing the dataset preview (do not include personal paths if sensitive).
2. Main attack-path view with a selected account and target.
3. Reachability matrix before selecting a cell.
4. Attack path after clicking a matrix cell.
5. Before-and-after simulation, plus the explanation table.
6. AD hierarchy for the generic company demo.
7. Generic import success preview and negative-import error message.
8. Terminal/test result showing number of automated tests passed.
9. Parallel Coordinates and Sunburst alternatives.

For each screenshot, mention whether the step **passed** or **failed**, and describe any unexpected behavior. Do not upload real company data here.

## Final Blackboard reminder

Submit source code, all necessary data, alternative implementations, setup guide, slides and videos. The final video needs a live running demonstration, and the professor must be able to run the project independently. The hosted public demo, if used, must stay on **synthetic data** only.
