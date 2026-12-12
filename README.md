# skydex

An open, PR-first ledger for astronomical findings of **any** kind — not limited to any subfield, wavelength, or object class.

Every merged finding at `findings/<id>.md` gets an instant interactive viewer and 1080p PNG/video share card at **`https://skydex.org/<id>`** (and open PRs preview live at **`https://skydex.org/pr/<number>`**), powered by the companion [skydex-web](../skydex-web) app.

## Contributing a finding

1. Read [report-astro-discovery.md](report-astro-discovery.md) before opening a PR.
2. Copy [findings/_template.md](findings/_template.md) to `findings/<your-id>.md` and fill in the fields that apply (`discoverer`, `kind`, `viewer`, `coords`, `identifiers`, and any viewer payload fields).
3. Open a pull request. The GitHub Action (`.github/workflows/check-finding.yml`) runs in seconds and reports:
   - **Repo hygiene & file receipts** (blocks bulk binaries, secrets, local paths, and silent deletions; prints `sha256` receipts for any attached data files).
   - **Viewer field check** (verifies the structured fields needed so `skydex.org/<id>` renders your finding cleanly, if you chose a `viewer`).
   - **Internal `skydex` cross-domain duplicate check** across all existing entries by shared identifiers/aliases or sky proximity.
   - **All-domain external catalog checks** (advisory, parallel, skipped for non-point findings): **SIMBAD**, **NED**, **Gaia DR3**, **ALeRCE/ZTF**, **AAVSO VSX**, **NASA Exoplanet Archive**, and **IMCCE SkyBoT**.
   - **Live preview link** (`https://skydex.org/pr/<number>`).

## Running the checker locally

```bash
python3 scripts/check_finding.py findings/<your-id>.md
# Offline only (hygiene + viewer schema + internal dedup, no network):
python3 scripts/check_finding.py --offline findings/<your-id>.md
```

## License

This repository is dual-licensed (see [LICENSE](LICENSE)):

- **Findings, follow-ups, data tables, and figures:** [CC BY 4.0](LICENSE-CONTENT)
- **Scripts, analysis code, and tooling:** [MIT License](LICENSE-CODE)

By submitting a pull request, you agree to license your contributed content under CC BY 4.0 and your contributed code under the MIT License while retaining copyright to your work.

