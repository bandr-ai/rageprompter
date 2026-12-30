"""Runs render.main() end to end with torch, the model download and VoxCPM stubbed, so no GPU or model is needed.
Needs numpy and soundfile (the install venv has them)."""
import contextlib, importlib.util, io, shutil, subprocess, sys, tempfile, types, unittest
from pathlib import Path
from unittest import mock

import numpy as np

HERE = Path(__file__).resolve().parent


class _Tensor:
    def __init__(self, a): self.a = a
    def squeeze(self): return self
    def float(self): return self
    def cpu(self): return self
    def numpy(self): return self.a


class _Layer:
    _base_scaling = 1.0
    def __init__(self): self.scaling = mock.Mock()


class _TTS:
    sample_rate = 16000
    def __init__(self): self.texts = []
    def modules(self): return [_Layer() for _ in range(192)]

    def generate_with_prompt_cache_streaming(self, target_text, **_):
        if _['prompt_cache'] is not None: raise AssertionError('Unexpected reference')
        self.texts.append(target_text)
        for _ in range(3): yield (_Tensor(np.full(160, .2, dtype=np.float32)),)


def _stubs(tts):
    torch = types.ModuleType('torch')
    torch.backends = types.SimpleNamespace(mps=types.SimpleNamespace(is_available=lambda: True))
    torch.inference_mode = contextlib.nullcontext
    hub = types.ModuleType('huggingface_hub')
    hub.snapshot_download = lambda *a, **k: '/stub/model'
    errors = types.ModuleType('huggingface_hub.errors')
    errors.LocalEntryNotFoundError = type('LocalEntryNotFoundError', (Exception,), {})
    voxcpm = types.ModuleType('voxcpm')
    model = types.SimpleNamespace(tts_model=tts, set_lora_enabled=lambda on: None)
    voxcpm.VoxCPM = types.SimpleNamespace(from_pretrained=lambda *a, **k: model)
    return {'torch': torch, 'huggingface_hub': hub, 'huggingface_hub.errors': errors, 'voxcpm': voxcpm}


class RenderTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.dir)
        for f in ['render.py', 'speech.py']: shutil.copy(HERE / f, self.dir)
        (self.dir / 'adapter').mkdir()
        shutil.copy(HERE / 'adapter/lora_weights.safetensors', self.dir / 'adapter')
        spec = importlib.util.spec_from_file_location('render_under_test', self.dir / 'render.py')
        self.render = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.render)
        self.tts = _TTS()

    def run_main(self, argv, stdin='', afplay=None):
        """Returns (exit code, stdout, stderr, stdout as it was when afplay started or None)."""
        out, err, seen = io.StringIO(), io.StringIO(), []
        def fake_run(cmd, **kw):
            seen.append(out.getvalue())
            self.assertEqual(cmd, [self.render.AFPLAY, str(self.dir / 'last.wav')])
            self.assertTrue((self.dir / 'last.wav').is_file(), 'audio must be saved before playback')
            if isinstance(afplay, BaseException): raise afplay
            return subprocess.CompletedProcess(cmd, afplay or 0)
        old = Path.cwd()
        self.addCleanup(lambda: __import__('os').chdir(old))
        sys.modules.pop('speech', None)
        with mock.patch.dict(sys.modules, _stubs(self.tts)), mock.patch.object(sys, 'argv', ['render.py', *argv]), \
             mock.patch.object(sys, 'stdin', io.StringIO(stdin)), mock.patch.object(self.render.subprocess, 'run', fake_run), \
             mock.patch.object(sys, 'path', [str(self.dir), *sys.path]), \
             contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                self.render.main(); code = 0
            except SystemExit as e:
                code = e.code if isinstance(e.code, int) else 1
                if not isinstance(e.code, int) and e.code is not None: err.write(str(e.code))
        sys.modules.pop('speech', None)
        return code, out.getvalue(), err.getvalue(), seen[0] if seen else None

    def test_wrong_adapter_fails_before_render(self):
        (self.dir / 'adapter/lora_weights.safetensors').write_bytes(b'wrong')
        code, _, err, before = self.run_main([], 'Hello')
        self.assertNotEqual(code, 0)
        self.assertIn('invalid V5 adapter', err)
        self.assertIsNone(before)

    def test_merged_snapshot_needs_no_adapter(self):
        (self.dir / 'model.safetensors').touch()
        shutil.rmtree(self.dir / 'adapter')
        self.tts.modules = mock.Mock(side_effect=AssertionError('Unexpected LoRA'))
        with mock.patch.dict(self.render.os.environ, RAGEPROMPTER_MERGED_DIR=str(self.dir)):
            code, _, err, _ = self.run_main([], 'Hello')
        self.assertEqual(code, 0, err)

    def test_setup_persists_and_clears_merged_snapshot(self):
        (self.dir / 'model.safetensors').touch()
        with mock.patch.dict(self.render.os.environ, RAGEPROMPTER_MERGED_DIR=str(self.dir)):
            self.assertEqual(self.run_main(['--setup'])[0], 0)
        self.assertEqual(self.render.resolve_model(False), (str(self.dir), False))
        self.assertNotEqual(self.run_main(['--setup'], afplay=3)[0], 0)
        self.assertEqual(self.render.resolve_model(False), (str(self.dir), False))
        self.assertEqual(self.run_main(['--setup'])[0], 0)
        self.assertFalse((self.dir / 'model.json').exists())

    def test_merged_hub_requires_pin(self):
        with mock.patch.dict(self.render.os.environ, RAGEPROMPTER_MERGED_REPO='test/merged',
                             RAGEPROMPTER_MERGED_REVISION='main'):
            with self.assertRaisesRegex(SystemExit, 'full commit SHA'):
                self.render.resolve_model(False)

    def test_stdin_render_plays_then_completes(self):
        code, out, err, before = self.run_main([], 'You keep pouring it IN. Why?\n')
        self.assertEqual(code, 0, err)
        self.assertEqual(self.tts.texts, ['You keep pouring it in. Why?'])
        self.assertIn('Rendering locally', before)
        self.assertIn('Playing synthetic voice: ' + str(self.dir / 'last.wav'), before)
        self.assertNotIn('pouring', before.lower())
        self.assertTrue(out.rstrip().endswith('Playback completed'))

    def test_setup_demo_text_only_after_playback(self):
        code, out, err, before = self.run_main(['--setup'])
        self.assertEqual(code, 0, err)
        self.assertIn('Check your volume', before)
        for spoiler in ['Demo input', 'Sample rant', 'bucket', 'Siri', 'SSD space']:
            self.assertNotIn(spoiler, before)
        after = out[len(before):]
        self.assertLess(after.index('Playback completed'), after.index('Demo input  → '))
        self.assertIn('Sample rant → ' + self.render.DEMO_TEXT, after)

    def test_afplay_failure_is_nonzero_with_replay(self):
        code, out, err, _ = self.run_main(['--setup'], afplay=3)
        self.assertNotEqual(code, 0)
        self.assertIn('afplay exit 3', err)
        self.assertIn("Replay: afplay " + str(self.dir / 'last.wav'), err)
        self.assertNotIn('Playback completed', out)
        self.assertNotIn('Sample rant', out)

    def check_playback_error(self, exc, word):
        code, out, err, _ = self.run_main([], 'Stop it.', afplay=exc)
        self.assertNotEqual(code, 0)
        self.assertIn(word, err)
        self.assertIn('Replay: afplay', err)
        self.assertNotIn('Playback completed', out)

    def test_afplay_missing(self): self.check_playback_error(FileNotFoundError('no afplay'), 'failed to start')

    def test_afplay_interrupted(self): self.check_playback_error(KeyboardInterrupt(), 'interrupted')

    def test_failure_before_save_names_no_replay(self):
        (self.dir / 'last.wav').write_bytes(b'stale')
        code, out, err, before = self.run_main([], '')
        self.assertNotEqual(code, 0)
        self.assertIn('Expected 1 to 1200 characters', err)
        self.assertIsNone(before)
        self.assertNotIn('Replay', err + out)

    def test_real_afplay_exit_status_is_used(self):
        """play() against real processes, not the fake run."""
        wav = self.dir / 'x.wav'; wav.write_bytes(b'')
        with mock.patch.object(self.render, 'AFPLAY', '/usr/bin/false'), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit) as e: self.render.play(wav, ['after'])
        self.assertIn('afplay exit 1', str(e.exception.code))
        out = io.StringIO()
        with mock.patch.object(self.render, 'AFPLAY', '/usr/bin/true'), contextlib.redirect_stdout(out):
            self.render.play(wav, ['after'])
        self.assertTrue(out.getvalue().endswith('Playback completed\nafter\n'))


if __name__ == '__main__':
    unittest.main()
