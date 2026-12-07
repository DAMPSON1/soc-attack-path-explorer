# Identity Relationship and Attack Path Explorer

An interactive visualization application for investigating relationships between Active Directory accounts, groups, computers, and privileged targets.

## Permission dictionary

The right-side **Permission dictionary** is a standalone, searchable reference. It does
not change node or edge highlighting. It explains common Active Directory access
rights and graph relationship types in plain language, with two examples and
typical authorized uses. It is a learning aid, not an authorization policy.

When a different dataset is loaded, the dictionary automatically lists its
additional relationship names. Any unrecognized name is clearly identified
as **meaning not verified**; it is not given a guessed explanation. New
definitions require validation against the exporting product's documentation.
Unknown relationship names accepted in generic JSON are retained as source
records for inspection but are not treated as traversable permission paths.

## Features

- **Attack-Path Network:** Explore directed relationships and inspect paths to selected targets.
- **Reachability Matrix:** Compare account-to-target reachability and shortest path lengths.
- **Relationship Simulation:** Select one or more relationship records and compare reachability before and after removal.
- **Interactive Investigation:** Filter by domain and target, choose accounts, inspect nodes, highlight connections, and reset the view.
- **Data Import:** Load the included sample or import compatible BloodHound ZIP and generic JSON datasets through the web interface.
- **Alternative Visualizations:** Generate Parallel Coordinates and Sunburst charts for comparison.

## Getting Started (Windows)

1. Install Python 3.13.
2. Download or clone this repository and open PowerShell in its folder.
3. Install dependencies:

   ```powershell
   py -3.13 -m pip install -r requirements.txt
   ```

4. Start the application:

   ```powershell
   py -3.13 app.py
   ```

5. Open **http://127.0.0.1:8050** in your browser.

Alternatively, run `START_WINDOWS.bat` to set up a virtual environment and launch the application.

## Loading a Dataset

The application starts with the bundled sample data. To use another dataset, open **Data Source** in the dashboard, choose a compatible JSON or BloodHound ZIP file, review the preview, and select **Load Dataset**. Select **Use Sample Dataset** to return to the example data.

The expected generic JSON structure is documented in [GENERIC_JSON_FORMAT.md](GENERIC_JSON_FORMAT.md), with an example in [import_examples/generic_company_demo.json](import_examples/generic_company_demo.json).

## Project Structure

| File or folder | Purpose |
|---|---|
| `app.py` | Interactive Dash application |
| `data_engine.py` | Graph construction, paths, reachability, and simulation calculations |
| `data_import.py` | Dataset validation and import processing |
| `visual_modes.py` | Network, hierarchy, and radial visualizations |
| `simulation_views.py` | Before-and-after comparison |
| `alternatives.py` | Parallel Coordinates and Sunburst |
| `assets/` | Dashboard styling |
| `ad_sampledata.zip` | Bundled sample dataset |
| `import_examples/` | Example generic JSON datasets |
| `tests/` | Automated tests |
| `render.yaml` | Cloud deployment configuration |

## Testing

Run `TEST_WINDOWS.bat` to execute the automated tests. Run `GENERATE_ALTERNATIVES_WINDOWS.bat` to generate the alternative visualizations.

See [README_LOCAL_TESTS.md](README_LOCAL_TESTS.md) for the testing workflow and [ALTERNATIVES_AND_EVALUATION.md](ALTERNATIVES_AND_EVALUATION.md) for the design comparison.

## Project Objective

The application supports three connected investigative tasks: **identify reachable privileged targets, explain the relationships that create those paths, and evaluate the effects of selected relationship changes.**

## Target-centered exploration
In the network tab, choose Target-centered exploration. Select one center from the investigation targets, set the maximum hops, and filter by object type or permission. Click any displayed object to highlight a route to the center. Select Investigate selected account to add a discovered user to the investigation.

## Multiple targets
Select multiple high-value targets in Investigation scope. The network combines their paths, the matrix compares account-target pairs, and simulation summarizes changes across the selected pairs. Select a route to examine the corresponding target-specific comparison.
