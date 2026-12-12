# LudoFlow — Arena Edition (0.1.0 preview)

**Every move matters.** An original dark arcade visual treatment of classic Ludo. No accounts, ads, subscriptions or real-money play. This is an independent project, not affiliated with any television series.

## First build (GitHub Actions)

1. Create a new, empty GitHub repository named `LudoFlow`. Upload the four bootstrap files at their exact paths, including `.github/workflows/android.yml`.
2. Enable Actions if necessary. Under Settings → Actions → General, allow read and write workflow permissions if you want automatic source persistence.
3. A push to `main` starts **LudoFlow Android APK**. Alternatively run it manually after all four files are present.
4. The workflow fetches the fixed upstream revision, applies the visual patch in a temporary directory, verifies the original rule files, installs dependencies, runs Flutter tests, and builds a debug-signed APK. It uploads `LudoFlow-source` and `LudoFlow-APK` artifacts and attempts a normal, non-force source push to `main`.
5. Download the APK artifact, extract it and install the APK on your device. Debug signing is for testing only; later debug builds from different runners may need uninstall/reinstall. If source push was denied, extract the source artifact and commit it manually without overwriting unrelated work.

Subsequent runs use imported source already in the repo instead of fetching upstream again. No API keys or signing secrets needed for a test build. Standard public GitHub-hosted runner terms apply. The upstream Flutter/Dart constraints need a compatible stable SDK; CI checks actual dependencies. APK and on-device gameplay have not been verified when this bootstrap is distributed.

## Included after import

- Original local player / bot selection (2–4 total players), original game rules, saved game resume, and dice animations.
- Dark arena theme by default with light/system choices retained, red and slate interface, recolored board, gradient tokens, original generated ambient/dice audio, new launcher icon, About dialog and source links.
- English UI for this preview; no network multiplayer, custom match rules, or Urdu localization yet.

## Attribution and license

Based on [Ludo by Sidhant947](https://github.com/sidhant947/Ludo), pinned commit `0f70de4b5dea189e9803d6d9c36dd4bd99d1d997`. Original game controller and model are unchanged. The bootstrap retains the upstream GPL-3.0 `LICENSE`, original README and source; `UPSTREAM.md` records modified files and their attribution. The modified project is distributed under GPL-3.0. The About dialog links to the original source and to the actual build repository via a compile-time value.

Before public distribution, verify all third-party dependency/asset licenses, preserve notices, provide corresponding source, review accessibility and privacy, and use a proper release signing process. Never upload a release key to a public repository.

## Local bootstrap checks

`python3 -B -m unittest discover -s tools -p 'test_*.py' -v`

With network access: `python3 -B tools/ludoflow_patch.py --bootstrap .`, then `flutter pub get`, `flutter gen-l10n`, `flutter test`, and `flutter build apk --debug`.
