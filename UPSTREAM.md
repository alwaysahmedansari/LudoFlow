# Upstream and modifications

Original project: [Ludo by Sidhant947](https://github.com/sidhant947/Ludo)

Pinned commit: `0f70de4b5dea189e9803d6d9c36dd4bd99d1d997`

GPL-3.0: retain original LICENSE and notices. Modified by LudoFlow project, 2026-12-12. Original game controller and model files are unchanged. The theme is an original fictional arcade aesthetic; no TV-show assets or affiliation. Audio is synthesized by the included Python script. Review third-party dependencies and any remaining assets before public distribution.

## Modified paths
- `.gitignore`
- `android/app/build.gradle.kts`
- `android/app/src/main/AndroidManifest.xml`
- `android/app/src/main/res/drawable/ludoflow_icon.xml`
- `assets/audio/arena.wav`
- `assets/audio/bgm.mp3 (removed)`
- `assets/audio/dice.mp3 (removed)`
- `assets/audio/dice.wav`
- `lib/l10n/app_en.arb`
- `lib/l10n/app_localizations_en.dart`
- `lib/main.dart`
- `lib/services/audio_service.dart`
- `lib/services/storage_service.dart`
- `lib/ui/core/theme/app_theme.dart`
- `lib/ui/features/game/ludo/ludo_board_widget.dart`
- `lib/ui/features/home/views/home_view.dart`
- `pubspec.yaml`
- `test/ludoflow_smoke_test.dart`

## Preserved game files (SHA-256 at import)
- `lib/logic/ludo_game_controller.dart`: `2ed0019d1890bb02fa257f3c579dfd17d07a238f8314a4ac82ad5e39c3a745a4`
- `lib/models/ludo_models.dart`: `05d9cc2d25c836b4b3c474db2b89139ae630cd0f5b3dfdcc99129298b298b2fd`
