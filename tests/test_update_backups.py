import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import enigma_hub as hub


class UpdateBackupTests(unittest.TestCase):
    def test_backup_precedes_replacement_and_backup_failure_keeps_installed_app(self):
        for fail in (False, True):
            with self.subTest(fail=fail), tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                installed = root / 'app'
                installed.mkdir()
                exe = installed / 'EnigmaDisk.exe'
                exe.write_bytes(b'old app')
                profile = root / 'profile'
                profile.mkdir()
                (profile / 'settings.json').write_text('{"language":"ru"}')
                payload = b'new verified app'
                release = dict(tag_name='v9.0.0', assets=[dict(name='EnigmaDisk-portable.exe', size=len(payload),
                    digest='sha256:' + hashlib.sha256(payload).hexdigest(), browser_download_url='https://github.com/d4rv1n17/Enigma-Disk/releases/download/v9.0.0/EnigmaDisk-portable.exe')])
                worker = hub.ProductWorker(hub.PRODUCTS[1], 'update', installed, backup_config=(root / 'backups', 'disk', profile, 'website'))
                results = []
                worker.done.connect(lambda *args: results.append(args))
                original = hub.hub_backups.create
                def backup(*args, **kwargs):
                    self.assertEqual(exe.read_bytes(), b'old app')
                    if fail:
                        raise OSError('cannot save settings snapshot')
                    return original(*args, **kwargs)
                with patch.object(hub, 'APPDATA', root), patch.object(hub, 'installed_version', return_value='1.0'), patch.object(hub, 'running_product', return_value=False), patch.object(hub, 'create_shortcuts'), patch.object(hub, 'urlopen', side_effect=[io.BytesIO(json.dumps(release).encode()), io.BytesIO(payload)]), patch.object(hub.hub_backups, 'create', side_effect=backup):
                    worker.run()
                self.assertEqual(exe.read_bytes(), b'old app' if fail else payload)
                self.assertEqual(bool(results[0][2]), fail)
                if not fail:
                    self.assertEqual(len(list((root / 'backups').glob('disk-*.json'))), 1)
