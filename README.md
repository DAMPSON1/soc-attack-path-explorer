# SOC Attack Path Explorer

Interactive cybersecurity graph visualization for investigating modeled paths to privileged targets.

## Features
- Directed attack-path network and path explanations
- Linked reachability matrix
- Before-and-after relationship-removal simulation
- Parallel Coordinates and Sunburst alternatives
- Synthetic BloodHound sample and local JSON importer
- Automated graph and import tests

## Run locally
1. Install Python 3.13.
2. Install requirements: `py -3.13 -m pip install -r requirements.txt`
3. Start: `py -3.13 app.py`
4. Visit http://127.0.0.1:8050

## Deployment
The included `render.yaml` configures Render to run `gunicorn app:server` and sets `SOC_CLOUD_MODE=1`. Public deployment is intended for **synthetic sample data only**.

## Project status
This repository is being initialized. The full source and bundled synthetic dataset must be added before it can run or deploy.

## Course submission
GitHub does not replace the full source, data, slides, video, and instructions required for Blackboard.
