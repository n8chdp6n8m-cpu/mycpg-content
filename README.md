# MY CPG – content and source

Revision app for Malaysian Clinical Practice Guidelines (family medicine exam preparation).

* `cpgs.json` – **the live content file.** The Android app downloads it from
  `https://raw.githubusercontent.com/n8chdp6n8m-cpu/mycpg-content/main/cpgs.json` each time it opens and
  uses it if its `contentVersion` is newer than what the phone has. Keep this repository public so the app can read it.
* `content-scripts/` – source of the summaries and MCQs. Every MCQ also needs an entry in `r_part*.py`: the summary section it tests and a one-line reason why each wrong option is wrong (build.py refuses to build without them). Regenerate with
  `cd content-scripts && python3 build.py ../cpgs.json --rev N` (N = 0, 1, 2… for several updates on the same day).
* `android/` – Kotlin/Compose app source (signing key is kept separately, not in this repo).
* `ios/` – SwiftUI version.

Summaries and MCQs are revision aids written from the published CPGs (MOH / AMM / MaHTAS) and may contain errors.
Guideline PDFs are not redistributed. Icons: Material Symbols (Apache 2.0).
