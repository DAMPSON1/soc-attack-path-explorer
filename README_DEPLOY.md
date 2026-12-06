# Identity Relationship and Attack Path Explorer — GitHub and Render deployment

This repository holds a Dash application and **synthetic** demonstration data. The locally tested BloodHound ZIP supplied separately by a user must **never** be uploaded to the repository or Render.

## GitHub
1. Create a new **private**, empty repository named `soc-attack-path-explorer` on GitHub. Do not initialize with README, license, or .gitignore.
2. Extract this archive, open PowerShell in its folder, then run:

```powershell
git init
git branch -M main
git add .
git commit -m "Initial Identity Relationship and Attack Path Explorer"
git remote add origin https://github.com/DAMPSON1/soc-attack-path-explorer.git
git push -u origin main
```

Git may ask you to sign into GitHub. Alternatively, use GitHub web **Add file → Upload files** after creating the repository.

## Render
1. At Render, select **New → Blueprint**, connect GitHub and choose the repository.
2. Render detects `render.yaml`. Review configuration and deploy.
3. Cloud mode uses the bundled synthetic sample and disables local private file imports.
4. Test the `/` dashboard and all three tabs, including simulation.

### Local run

```powershell
py -3.13 -m pip install -r requirements.txt
py -3.13 app.py
```
Open http://127.0.0.1:8050.

### Blackboard
The GitHub repository is additional convenience, **not** a substitute for submitting actual code, synthetic data, slides, alternative project files and video to Blackboard.

### Review status
The Render configuration is prepared but has **not** been live-deployed or browser-tested on Render. Verify before depending on a hosted URL.
