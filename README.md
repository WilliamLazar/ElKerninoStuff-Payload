<img align="right" src="assets/elkerninostuff.png" width="64" alt="EK">

# ElKerninoStuff for PS5

Independent release metadata for [Fenix46 and contributors](https://github.com/Fenix46/kstuff-ng-14.xx). Read [payloads.json](payloads.json) as data. This catalogue has no installer, executable URLs, asset downloads or loader support.

## Current release

The first record is the most recently published stable release by UTC publication time. An optional second record tracks the most recently published GitHub prerelease, even if older than stable. GitHub flags determine the channel. Drafts are ignored. Each record links to complete upstream release notes through details_url. The description is a reviewed summary when available. Upstream Markdown is never copied automatically.

## Compatibility

The [v0.1.4 compatibility table](https://github.com/Fenix46/kstuff-ng-14.xx/blob/v0.1.4/README.md#compatibility) lists seven retail FPKG profiles. Its 14.23 test covers installation and one game launch. This is a developer report. No independent hardware results have been verified here. Empty lists and null indicate missing evidence. For new releases review the tagged documentation, update record() and the schema together, and cite evidence before adding any claims. Never carry test results between releases.

## Automatic updates

Actions checks at minute 17 hourly and supports Run workflow on main. The repository needs Actions enabled and contents write permission on main. The workflow reads GitHub release JSON only. It completes pagination before invoking the updater. Failed checks leave the committed catalogue intact. Inspect failed runs before retrying. A removed prerelease disappears on a successful refresh. Stable rollbacks require manual review.

From the repository root with Python 3.11+, jq and an authenticated GitHub CLI, run these commands in a virtual environment.

```sh
python3 -m pip install -r requirements.txt
python3 -B -m unittest discover -s tests -v
python3 -B scripts/update.py --validate
bash scripts/check.sh
```

## Credits and licensing

The layout follows [WilliamLazar/nexHEN-Payload](https://github.com/WilliamLazar/nexHEN-Payload) and naming from itsPLK’s PS5 Payload Manager format. ElKerninoStuff continues EchoStretch’s kstuff-ng, based on sleirsgoevy’s kstuff. See the [upstream GPL-3.0 license](https://github.com/Fenix46/kstuff-ng-14.xx/blob/v0.1.4/LICENSE). No upstream program, artwork or nexHEN icon is included. No separate redistribution license has been selected for this repository.

## Share and maintain the catalogue

[Public JSON feed](https://raw.githubusercontent.com/WilliamLazar/ElKerninoStuff-Payload/main/payloads.json) · [Workflow history](https://github.com/WilliamLazar/ElKerninoStuff-Payload/actions/workflows/update-elkerninostuff.yml)

1. To refresh early, open Workflow history and choose **Run workflow** on **main**.
2. Open the resulting run and check the update job. An unchanged result is normal when the release data matches.
3. Review the public JSON feed for version, channel and publication date. Use details_url for release notes.
4. For a new version, check its tagged README before updating the reviewed evidence in scripts/update.py and payloads.schema.json. Regenerate the catalogue and run the tests before committing all three files together.

The EK monogram is original catalogue artwork. The editable SVG and 64×64 PNG are in assets. The icons.json file embeds the same PNG for both channels. This public feed is for release tracking only and cannot install or launch software in PS5 Payload Manager.
