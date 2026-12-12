import 'package:flutter_test/flutter_test.dart';
import 'package:ludo/models/ludo_models.dart';
import 'package:ludo/ui/core/theme/app_theme.dart';
import 'package:ludo/l10n/app_localizations_en.dart';

void main() {
  test('original 52-cell track and eight safe cells are retained', () {
    expect(LudoTrack.outerPath.length, 52);
    expect(LudoTrack.outerPath.toSet().length, 52);
    expect(LudoTrack.safeIndices.length, 8);
    expect(LudoPlayer.values.map((p) => p.startIndex).toList(), [0, 13, 26, 39]);
  });
  test('token states keep upstream yard, track, home lane and finish', () {
    final t = LudoToken(id: 0, player: LudoPlayer.red);
    expect(t.isAtYard, isTrue);
    t.step = 0;
    expect(t.isOnTrack, isTrue);
    t.step = 51;
    expect(t.isInHomeRun, isTrue);
    t.step = 56;
    expect(t.isHome, isTrue);
  });
  test('arena theme and English identity are applied', () {
    expect(AppColors.dark.canvas.toARGB32(), 0xFF080C13);
    expect(AppLocalizationsEn().appTitle, 'LudoFlow');
    expect(AppLocalizationsEn().play, 'Enter the arena');
  });
}
