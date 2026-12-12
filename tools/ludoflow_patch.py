"""Import a pinned GPL-3.0 upstream and apply LudoFlow's independent visual layer.
Modified files are recorded in UPSTREAM.md. Game rules/controller are untouched.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import random
import re
import shutil
import struct
import subprocess
import tempfile
import wave

UPSTREAM_URL = 'https://github.com/sidhant947/Ludo.git'
UPSTREAM_REV = '0f70de4b5dea189e9803d6d9c36dd4bd99d1d997'
DARK_COLORS = {
    'canvas':'080C13', 'surface':'101722', 'card':'141D2B', 'bevel':'29384B',
    'border':'35485E', 'text':'F3F6FB', 'textMuted':'A6B6C9', 'boardBed':'0A1019',
    'trackCell':'182434', 'trackBorder':'364B61', 'starColor':'FFE6A0',
    'diceInactive':'182434', 'diceInactiveBevel':'0B121D', 'diceInactiveDot':'E3EDF8',
    'locked':'19222E', 'lockedBevel':'101720', 'lockedText':'8696A9',
    'mint':'B72B4C', 'mintBevel':'65162D', 'mintText':'FFFFFF',
    'sky':'233C54', 'skyBevel':'122333', 'skyText':'D8EDFF',
    'peach':'9F294A', 'peachBevel':'57182A', 'peachText':'FFEAF0',
    'butter':'F2CB6B', 'butterBevel':'806125', 'butterText':'241A0A',
}
STRINGS = {'appTitle':'LudoFlow', 'play':'Enter the arena', 'startGame':'Start match',
           'humans':'LOCAL PLAYERS', 'bots':'COMPUTER PLAYERS', 'gameSetup':'Match setup',
           'playAgain':'Play again', 'matchStandings':'Match results',
           'playerTakesFirst':'{playerName} wins the match!'}
GRADLE_SIGNING_START = '    signingConfigs {'
CREDITS = '''  void _showCredits() {
    const repository = String.fromEnvironment('PROJECT_REPOSITORY');
    showDialog<void>(
      context: context,
      builder: (dialogContext) => AlertDialog(
        title: const Text('About LudoFlow'),
        content: const SingleChildScrollView(
          child: Text('Original technology: Ludo by Sidhant947. The original game rules, computer opponents, match saving and Flutter architecture are retained.\\n\\nLudoFlow changes: arena theme, board styling, original synthesized audio, independent app identity and automated build.\\n\\nGPL-3.0. Independent derivative, not affiliated with any television show. No ads, accounts or real-money play.'),
        ),
        actions: [
          TextButton(onPressed: () => _openUrl('https://github.com/sidhant947/Ludo'), child: const Text('Original source')),
          if (repository.isNotEmpty)
            TextButton(onPressed: () => _openUrl(repository), child: const Text('LudoFlow source')),
          TextButton(onPressed: () => Navigator.pop(dialogContext), child: const Text('Close')),
        ],
      ),
    );
  }

'''
HERO = '''                      const Spacer(),
                      Center(
                        child: Container(
                          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                          decoration: BoxDecoration(
                            color: colors.peach.withValues(alpha: 0.18),
                            border: Border.all(color: colors.peach),
                            borderRadius: BorderRadius.circular(8),
                          ),
                          child: Text('ARENA  /  01', style: TextStyle(color: colors.text, fontSize: 12, fontWeight: FontWeight.w800, letterSpacing: 3)),
                        ),
                      ),
                      const SizedBox(height: 18),
                      Center(
                        child: Text(
                          l10n.appTitle,'''
ICON = '''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
  <path android:fillColor="#080C13" android:pathData="M0,0H108V108H0Z"/>
  <path android:fillColor="#142334" android:strokeColor="#E55372" android:strokeWidth="3" android:pathData="M54,14L94,54L54,94L14,54Z"/>
  <path android:fillColor="#E55372" android:pathData="M32,32H49V49H32ZM59,32H76V49H59ZM32,59H49V76H32ZM59,59H76V76H59Z"/>
  <path android:fillColor="#F3F6FB" android:pathData="M54,48L60,54L54,60L48,54Z"/>
</vector>\n'''

def replace_once(src, old, new):
    n=src.count(old)
    if n!=1:
        raise ValueError(f'Expected one match, found {n}: {old[:100]!r}')
    return src.replace(old,new,1)

def patch_palette(src):
    match=re.search(r'static const dark = AppColors\(\n.*?\n  \);',src,re.S)
    if not match:
        raise ValueError('Dark palette not found')
    part=match.group(0)
    for key,val in DARK_COLORS.items():
        part,n=re.subn(r'(?m)(^    '+re.escape(key)+r': Color\()0x[0-9A-Fa-f]{8}(\),)',lambda m:m[1]+'0xFF'+val+m[2],part)
        if n!=1: raise ValueError(f'Unexpected palette key: {key}')
    return src[:match.start()]+part+src[match.end():]

def patch_arb(src):
    data=json.loads(src)
    for k,v in STRINGS.items():
        if k not in data: raise ValueError(f'Missing localization: {k}')
        data[k]=v
    return json.dumps(data,ensure_ascii=False,indent=2)+'\n'

def patch_gradle(src):
    src=replace_once(src,'applicationId = "com.sidhant.ludo"','applicationId = "com.ludoflow.arena"')
    start=src.index(GRADLE_SIGNING_START)
    end=src.index('    buildTypes {',start)
    src=src[:start]+src[end:]
    return replace_once(src,'signingConfig = signingConfigs.getByName("release")','signingConfig = signingConfigs.getByName("debug")')

def make_audio(folder):
    folder.mkdir(parents=True,exist_ok=True)
    rate=22050
    rng=random.Random(140)
    for name,duration in [('arena.wav',8),('dice.wav',0.24)]:
        with wave.open(str(folder/name),'wb') as w:
            w.setparams((1,2,rate,0,'NONE','not compressed'))
            out=bytearray()
            for i in range(round(rate*duration)):
                t=i/rate
                if name=='arena.wav':
                    # Phase-aligned low-level ambient synth; no external samples.
                    pulse=(0.55+0.45*math.cos(2*math.pi*0.5*t))
                    v=0.105*pulse*(math.sin(2*math.pi*55*t)+0.36*math.sin(2*math.pi*82.5*t)+0.16*math.sin(2*math.pi*110*t))
                    v+=0.025*math.sin(2*math.pi*165*t)*math.sin(2*math.pi*0.125*t)**2
                else:
                    v=0.22*math.exp(-t*25)*(0.65*math.sin(2*math.pi*185*t)+0.35*rng.uniform(-1,1))
                    v*=min(1,t/0.003,max(0,(duration-t)/0.008))
                out.extend(struct.pack('<h',round(max(-1,min(1,v))*32767)))
            w.writeframes(out)

def edit(root, path, fn):
    p=root/path
    p.write_text(fn(p.read_text(encoding='utf-8')),encoding='utf-8')

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def patch(root):
    controller=root/'lib/logic/ludo_game_controller.dart'
    rules=root/'lib/models/ludo_models.dart'
    original={str(p.relative_to(root)):sha(p) for p in [controller,rules]}
    changed=[]
    def e(path,fn):
        edit(root,path,fn);changed.append(path)
    def rep(path,old,new): e(path,lambda s:replace_once(s,old,new))
    theme='lib/ui/core/theme/app_theme.dart'
    e(theme,patch_palette)
    rep(theme,'colorScheme: const ColorScheme.dark(\n      primary: Color(0xFF009900),\n      secondary: Color(0xFFFF4B4B),\n      surface: Color(0xFF1F222B),','colorScheme: const ColorScheme.dark(\n      primary: Color(0xFFE55372),\n      secondary: Color(0xFF88D9F5),\n      surface: Color(0xFF101722),')
    rep('lib/services/storage_service.dart',"      _ => ThemeMode.system,","      'system' => ThemeMode.system,\n      _ => ThemeMode.dark,")
    rep('lib/main.dart','ValueNotifier<ThemeMode>(ThemeMode.system)','ValueNotifier<ThemeMode>(ThemeMode.dark)')
    e('lib/l10n/app_en.arb',patch_arb)
    def generated(s):
        for k,old in {'appTitle':'Ludo','play':'Play','startGame':'Start Game','humans':'HUMANS','bots':'BOTS','gameSetup':'Game Setup','playAgain':'Play Again','matchStandings':'Match Standings'}.items():
            s=replace_once(s,f"String get {k} => '{old}';",f"String get {k} => '{STRINGS[k]}';")
        return replace_once(s,"return '$playerName Takes #1!';","return '$playerName wins the match!';")
    e('lib/l10n/app_localizations_en.dart',generated)
    home='lib/ui/features/home/views/home_view.dart'
    rep(home,'  void _startMatch() {',CREDITS+'  void _startMatch() {')
    rep(home,"icon: Icons.favorite_rounded,\n                iconColor: Colors.red,\n                onPressed: () => _openUrl('https://ko-fi.com/sidhant947'),","icon: Icons.info_outline,\n                iconColor: colors.text,\n                onPressed: _showCredits,")
    rep(home,'                      const Spacer(),\n                      Center(\n                        child: Text(\n                          l10n.appTitle,',HERO)
    rep(home,'fontSize: 58,','fontSize: 46,')
    rep(home,'color: colors.bevel,\n                                offset: const Offset(0, 5),','color: colors.peach.withValues(alpha: 0.55),\n                                blurRadius: 16,\n                                offset: const Offset(0, 2),')
    rep(home,'                      const Spacer(),\n                      TangibleCard(','                      const SizedBox(height: 12),\n                      Center(child: Text(\'EVERY MOVE MATTERS\', style: TextStyle(color: colors.textMuted, fontSize: 11, letterSpacing: 2.8, fontWeight: FontWeight.w700))),\n                      const Spacer(),\n                      TangibleCard(')
    board='lib/ui/features/game/ludo/ludo_board_widget.dart'
    rep(board,'final yardPaint = Paint()..color = displayColor;', 'final yardPaint = Paint()..color = Color.lerp(colors.boardBed, displayColor, isActive ? 0.22 : 0.10)!;')
    rep(board,'..color = displayBevel\n      ..style = PaintingStyle.stroke','..color = displayColor\n      ..style = PaintingStyle.stroke')
    rep(board,'final innerBorderPaint = Paint()\n      ..color = colors.border','final innerBorderPaint = Paint()\n      ..color = displayColor.withValues(alpha: 0.72)')
    rep(board,'final fillPaint = Paint()..color = fill;','final fillPaint = Paint()..color = Color.lerp(colors.trackCell, fill, fill == colors.trackCell ? 0.0 : 0.60)!;')
    rep(board,'final pinPaint = Paint()..color = color;', '''final pinPaint = Paint()
      ..shader = LinearGradient(
        begin: Alignment.topLeft,
        end: Alignment.bottomRight,
        colors: [Color.lerp(color, Colors.white, 0.20)!, color, bevelColor],
      ).createShader(Rect.fromLTWH(0, 0, w, h));''')
    rep(board,'final innerPaint = Paint()..color = Colors.white.withValues(alpha: 0.85);\n    canvas.drawCircle(Offset(cx, cy), innerR, innerPaint);','''final innerPaint = Paint()..color = Colors.white.withValues(alpha: 0.92);
    canvas.drawCircle(Offset(cx, cy), innerR, innerPaint);
    canvas.drawCircle(Offset(cx, cy), innerR * 0.56, Paint()..color = bevelColor);''')
    # Keep all game positions, colors, movement rules and bot code exactly upstream.
    e('android/app/build.gradle.kts',patch_gradle)
    rep('android/app/src/main/AndroidManifest.xml','android:label="Ludo"','android:label="LudoFlow"')
    rep('android/app/src/main/AndroidManifest.xml','android:icon="@mipmap/ic_launcher"','android:icon="@drawable/ludoflow_icon"')
    icon=root/'android/app/src/main/res/drawable/ludoflow_icon.xml'
    icon.write_text(ICON,encoding='utf-8');changed.append(str(icon.relative_to(root)))
    e('lib/services/audio_service.dart',lambda s:s.replace("'bgm.mp3'","'arena.wav'").replace("'dice.mp3'","'dice.wav'"))
    audio=root/'assets/audio';make_audio(audio)
    for file in ['arena.wav','dice.wav']: changed.append('assets/audio/'+file)
    for file in ['bgm.mp3','dice.mp3']:
        p=audio/file
        if p.exists():p.unlink();changed.append('assets/audio/'+file+' (removed)')
    rep('pubspec.yaml','version: 1.0.5+6','version: 0.1.0+1')
    gitignore=root/'.gitignore'
    gitignore.write_text(gitignore.read_text().replace('/test/\n', '')+ '\n# Bootstrap Python cache\n__pycache__/\n*.py[cod]\n',encoding='utf-8');changed.append('.gitignore')
    test=root/'test/ludoflow_smoke_test.dart';test.parent.mkdir(exist_ok=True)
    test.write_text('''import 'package:flutter_test/flutter_test.dart';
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
''',encoding='utf-8');changed.append(str(test.relative_to(root)))
    for p,h in original.items():
        if sha(root/p)!=h:raise RuntimeError(f'Upstream game logic changed: {p}')
    (root/'UPSTREAM.md').write_text('# Upstream and modifications\n\nOriginal project: [Ludo by Sidhant947](https://github.com/sidhant947/Ludo)\n\nPinned commit: `'+UPSTREAM_REV+'`\n\nGPL-3.0: retain original LICENSE and notices. Modified by LudoFlow project, 2026-12-12. Original game controller and model files are unchanged. The theme is an original fictional arcade aesthetic; no TV-show assets or affiliation. Audio is synthesized by the included Python script. Review third-party dependencies and any remaining assets before public distribution.\n\n## Modified paths\n'+'\n'.join('- `'+p+'`' for p in sorted(set(changed)))+'\n\n## Preserved game files (SHA-256 at import)\n'+'\n'.join('- `'+p+'`: `'+h+'`' for p,h in original.items())+'\n',encoding='utf-8')

def git(root,*args):
    return subprocess.check_output(['git','-C',str(root),*args])

def bootstrap(dest):
    dest=dest.resolve()
    if (dest/'UPSTREAM.md').exists():
        if not (dest/'lib/main.dart').is_file():raise RuntimeError('Incomplete imported project')
        print('Source already imported; keeping local modifications.')
        return
    if (dest/'lib').exists() or (dest/'android').exists():raise RuntimeError('Refusing to overwrite existing source without UPSTREAM.md')
    with tempfile.TemporaryDirectory(prefix='ludoflow-') as tmp:
        src=Path(tmp)/'upstream';src.mkdir()
        git(src,'init','-q');git(src,'fetch','--depth=1',UPSTREAM_URL,UPSTREAM_REV);git(src,'checkout','--detach','FETCH_HEAD')
        if git(src,'rev-parse','HEAD').decode().strip()!=UPSTREAM_REV:raise RuntimeError('Unexpected upstream SHA')
        tracked=git(src,'ls-files','-z').decode().split('\0');tracked=[x for x in tracked if x]
        patch(src)
        # Retain upstream license and source, not its release automation or store listings.
        for f in [x for x in src.rglob('*') if x.is_file() and '.git' not in x.relative_to(src).parts]:
            rel=f.relative_to(src)
            if rel.parts[0] in ('.github','fastlane'):continue
            if f.is_symlink():raise RuntimeError(f'Unexpected upstream symlink: {rel}')
            if rel==Path('README.md'):rel=Path('UPSTREAM-README.md')
            target=dest/rel
            if target.exists():raise RuntimeError(f'Refusing to overwrite {target}')
        for f in [x for x in src.rglob('*') if x.is_file() and '.git' not in x.relative_to(src).parts]:
            rel=f.relative_to(src)
            if rel.parts[0] in ('.github','fastlane'):continue
            if rel==Path('README.md'):rel=Path('UPSTREAM-README.md')
            target=dest/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,target)
        print(f'Imported {len(tracked)} upstream tracked paths (excluding old CI/store metadata); applied arena patch.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bootstrap',type=Path,default=Path('.'))
    args=parser.parse_args();bootstrap(args.bootstrap)
