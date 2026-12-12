import json
import tempfile
import unittest
import wave
from pathlib import Path
import ludoflow_patch as p

class PatchTests(unittest.TestCase):
    def test_exact_replacement_fails_closed(self):
        for source in ('absent', 'marker marker'):
            with self.assertRaises(ValueError):
                p.replace_once(source, 'marker', 'new')
        self.assertEqual(p.replace_once('a marker b', 'marker', 'new'), 'a new b')

    def test_dark_palette_only(self):
        light = 'static const light = AppColors(\n    canvas: Color(0xFFFFFFFF),\n  );'
        dark = 'static const dark = AppColors(\n' + ''.join(f'    {key}: Color(0xFFFFFFFF),\n' for key in p.DARK_COLORS) + '  );'
        result = p.patch_palette(light + '\n' + dark)
        self.assertTrue(result.startswith(light))
        for key, value in p.DARK_COLORS.items():
            self.assertIn(f'{key}: Color(0xFF{value})', result)

    def test_palette_rejects_missing_key(self):
        with self.assertRaises(ValueError):
            p.patch_palette('static const dark = AppColors(\n  );')

    def test_localized_strings(self):
        src = json.dumps({'appTitle':'Ludo','play':'Play','startGame':'Start Game','humans':'HUMANS','bots':'BOTS','gameSetup':'Game Setup','playAgain':'Play Again','matchStandings':'Match Standings','playerTakesFirst':'{playerName} Takes #1!','@playerTakesFirst':{'placeholders':{'playerName':{'type':'String'}}}})
        result = json.loads(p.patch_arb(src))
        self.assertEqual(result['appTitle'], 'LudoFlow')
        self.assertEqual(result['play'], 'Enter the arena')
        self.assertIn('{playerName}', result['playerTakesFirst'])
        self.assertEqual(result['@playerTakesFirst'],json.loads(src)['@playerTakesFirst'])

    def test_gradle_debug_signing_no_secret(self):
        s = 'import java.util.Properties\n\n'+p.GRADLE_SIGNING_START+'\n old config\n    buildTypes {\n        release {\n            signingConfig = signingConfigs.getByName("release")\n        }\n    }\n    applicationId = "com.sidhant.ludo"'
        r=p.patch_gradle(s)
        self.assertIn('applicationId = "com.ludoflow.arena"',r)
        self.assertIn('signingConfigs.getByName("debug")',r)
        self.assertNotIn('old config',r)

    def test_original_audio_files_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            p.make_audio(folder)
            for name,seconds in [('arena.wav',8),('dice.wav',0.24)]:
                with wave.open(str(folder/name),'rb') as w:
                    self.assertEqual(w.getnchannels(),1)
                    self.assertEqual(w.getsampwidth(),2)
                    self.assertEqual(w.getframerate(),22050)
                    self.assertAlmostEqual(w.getnframes()/22050,seconds,places=2)
                    self.assertTrue(any(w.readframes(w.getnframes())))

    def test_repo_link_is_dynamic_and_credit_present(self):
        self.assertIn('https://github.com/sidhant947/Ludo',p.CREDITS)
        self.assertIn('PROJECT_REPOSITORY',p.CREDITS)
        self.assertIn('GPL-3.0',p.CREDITS)

if __name__ == '__main__':
    unittest.main()
