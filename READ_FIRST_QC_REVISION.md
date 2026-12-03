# SOC Attack Path Explorer — Windows Review Build

## Start
1. Extract the ZIP file to a NEW folder, not on top of an earlier build.
2. Open PowerShell inside `SOC_BloodHound_Dash`.
3. Start using `py -3.13 app.py` if required libraries are already installed.
   Otherwise run `./START_WINDOWS.bat` in PowerShell.
4. Open http://127.0.0.1:8050 (close previous copies with Ctrl+C first).

## Changes reviewed
- **Simulation relationship choices now come from the selected source-to-target paths**, not whichever alternative graph layout is shown. AD hierarchy mode no longer empties the list.
- After a simulated removal, the same baseline choices remain available. Reset restores the original graph.
- Clicking the ranking bar or matrix cell now updates the selected account and target **without changing the active tab**. The matrix includes a separate `Open selected path in network` button.
- A node-focus store powers the highlight. `Reset node focus` clears its state; changing graph elements also resets that focus.
- The color legend now identifies Users, Groups, Computers, Domains, Targets, Shared outlines and Other nodes. The account bars use blue for selected and teal for other accounts. Bar length is number of reachable high-value targets, not a user-risk probability.
- A simulated relationship *record* removal may leave the same directed pair if a second record exists. Before/after text differentiates this.

## Quick manual evaluation
1. Open network tab, select five accounts and `ACTIVE DIRECTORY ADMINISTRATORS@WRAITH.CORP` as target. Test each graph mode. All modes should retain a populated relationship selector on the simulation tab.
2. From the **reachability matrix** tab, select a cell. It should remain on the matrix; the selection summary and selected accounts should update. Click `Open selected path in network` to switch intentionally.
3. While on **simulation** tab, click a bar in the left account comparison. The tab should remain simulation and your chosen account should be moved to the selection.
4. Open network, click any node: unrelated nodes fade. Click `Reset node focus`: all return to normal. Try clicking another node and resetting again.
5. The legend should distinguish types and status. The unusually long `ADMINISTRATOR` bar simply indicates more reachable high-value target groups, not an error; hover to confirm the count.
6. In simulation tab, choose a relationship and press `Simulate removal`, then `Restore`. Inspect before/after tables. An unchanged graph is a valid result when an alternative or duplicate connection remains.
7. Import the included generic JSON in the Data Source panel; check validation/preview and load. Use `Use sample dataset` to restore sample.
8. Run `py -3.13 -m unittest discover -s tests -v` from the project folder.

## Limits of this validation
The source, import behavior, graph analyses and options were tested with Python automated tests. The complete interactive Dash UI could not be browser-tested in the build environment because Dash dependencies were unavailable and package installation was blocked. Items 1–7 require your Windows browser confirmation; please send screenshots or errors and we will iterate.
