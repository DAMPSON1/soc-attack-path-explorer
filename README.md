# Group D — SOC Attack Path Explorer (Local JSON Import Test Edition)

The project is an interactive, directed-graph teaching prototype for explaining **why** accounts may reach privileged identity targets, with an interactive reachability matrix and a modeled before/after relationship-removal experiment. Results are graph-structural indicators, not proof of a viable exploit.

## Quick start — Windows

1. Extract all project files to a normal folder.
2. Install Python 3.13.x 64-bit, including the `py` launcher.
3. Double-click `START_WINDOWS.bat`; it creates `.venv` and installs dependencies.
4. Choose **1** for the built-in synthetic BloodHound sample or **2** to select a compatible local BloodHound ZIP / generic JSON.
5. Review the import summary, type `y`, and open **http://127.0.0.1:8050**.

For the complete testing workflow and screenshot list, see **README_LOCAL_TESTS.md**. For JSON format specifications, see **GENERIC_JSON_FORMAT.md**. A ready-made generic dataset is in **import_examples/generic_company_demo.json**.

## Source and evaluation

- `app.py`: main three-tab Dash interface and linked interactions.
- `data_engine.py`: directed graph and reachability calculation.
- `data_import.py`: conservative local JSON/ZIP schema checks and generic-to-canonical transformation.
- `data_source_launcher.py`: pre-launch local file selection, validation preview and confirmation.
- `visual_modes.py`: hierarchy and network layouts.
- `simulation_views.py`: before/after visual comparison.
- `alternatives.py`: separate Parallel Coordinates and Sunburst alternatives.
- `tests/`: graph, simulation, alternative and import validation tests.
- `TEST_WINDOWS.bat` and `GENERATE_ALTERNATIVES_WINDOWS.bat`: reproduce the tests and alternatives.

## Limitations and safety

Use the bundled dataset for classroom demonstrations and any public cloud deployment. The generic importer supports **only documented explicit object and edge schemas**, not arbitrary Active Directory JSON. The local importer does not change real directory data. The analysis models directed graph reachability and may omit prerequisites of real-world permissions. Data source selection happens before startup to avoid mixing datasets between sessions. Treat actual organizational exports as confidential and do not upload them into a publicly hosted instance.

This is a **candidate for local acceptance testing**, not the final Blackboard submission. Its code-level tests passed, but end-to-end dashboard browser interactions require checking on your laptop.
