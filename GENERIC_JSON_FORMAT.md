# Local Data Source Import — Supported Formats

**Use only on a trusted local computer.** The public/cloud classroom demo is synthetic-data-only. Do not upload a company's identity data into the cloud demo.

## Choosing data

Run `START_WINDOWS.bat`. The launcher offers:

1. Bundled synthetic BloodHound sample (`ad_sampledata.zip`)
2. Local file import (a compatible BloodHound ZIP or generic JSON)

The launcher validates the selected file, shows counts, and asks whether to start the dashboard. It does not change the bundled sample. Generic JSON is converted to an intermediate ZIP in a temporary local folder, which is removed when the dashboard exits normally. No data is transmitted to an outside server by the importer. The Python application itself runs on a local Dash web server; protect access to that computer.

### Option A — BloodHound JSON ZIP

Choose a ZIP containing compatible BloodHound JSON records with `meta.type`, a `data` array, and `ObjectIdentifier` / `Properties` values. The archive must have relevant relationship-bearing fields and represent accounts and privileged targets for meaningful investigations. The parser supports a conservative subset of explicit edges. It is not a complete or drop-in replacement for BloodHound analysis.

### Option B — Generic JSON (without BloodHound)

See `import_examples/generic_company_demo.json`. A single UTF-8 JSON document can use `objects` and `relationships` arrays:

```json
{
  "objects": [
    {"id": "U1", "name": "Alice@EXAMPLE.LOCAL", "type": "User", "domain": "EXAMPLE.LOCAL"},
    {"id": "G1", "name": "DOMAIN ADMINS@EXAMPLE.LOCAL", "type": "Group", "domain": "EXAMPLE.LOCAL"}
  ],
  "relationships": [
    {"source": "U1", "target": "G1", "type": "MemberOf"}
  ]
}
```

The alternative key names `nodes` / `edges` are accepted. Separate top-level arrays named `users`, `groups`, `computers`, `domains`, `ous`, `containers`, `gpos` are also accepted, with `relationships` for directed links.

Object `type` must be one of `User`, `Group`, `Computer`, `Domain`, `Ou`, `Container`, or `Gpo`. Every object needs a unique string `id`, string `name`, and supported `type`. The optional `domain` and `description` are text.

Each relationship needs an existing `source` and `target` object ID and a **supported exact relationship type**. Examples: `MemberOf`, `GenericAll`, `WriteDacl`, `AddMember`, `AdminTo`, `CanRDP`, `HasSession`, and `ContainedBy`. Direction is significant. The complete allow-list is in `data_import.py`.

`MemberOf`: source identity/member -> target Group. `ContainedBy`: source child -> target parent (for the hierarchy view only). Other allowed relationships are interpreted by the project's simplified reachability model and may have requirements absent from the JSON. **Do not interpret every directed path as a real exploit chain.**

The dashboard discovers privileged targets by Group names containing `DOMAIN ADMINS@` or `ENTERPRISE ADMINS@` (case-insensitive). If no such group or no User object exists, import is rejected to avoid launching a dashboard without useful options. With a JSON containing no relationships, attack-path analysis cannot be performed.

## Validation limits

- JSON or ZIP input up to 25 MB; each JSON file within an archive up to 24 MB; expanded ZIP content up to 85 MB.
- Maximum 50,000 objects and 120,000 relationship entries.
- Duplicate object IDs, unresolved edge references, unsupported relation names, invalid JSON, encrypted ZIP entries and ZIP path traversal are rejected.
- No arbitrary code in a JSON file is executed.
- Input is only selected and loaded after an explicit local confirmation.

## Constraints

- This is a course prototype with a controlled schema, not automatic interpretation of arbitrary JSON or comprehensive Active Directory collection.
- Files containing user information alone will not provide enough information for attack-path analysis.
- This importer runs **before** the dashboard starts; changing datasets requires exiting and running `START_WINDOWS.bat` again. This prevents cross-dataset graph state from being mixed during a session.
- Imported enterprise data can be sensitive. Use a trusted, protected workstation; do not share screenshots, ZIP files, or detailed identifiers publicly.
