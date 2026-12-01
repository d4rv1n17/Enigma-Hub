import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile
import hub_packages as packages


def archive(root, files):
    file = Path(root) / 'package.zip'
    with zipfile.ZipFile(file, 'w') as out:
        for name, content in files.items():
            out.writestr(name, content)
    return file


class ControlPackageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.folder = self.root / 'Enigma Control'
        self.payload = {'EnigmaControl.exe': b'old executable', 'Assets/enigma-control.ico': b'old icon'}

    def install(self, files=None, version='4.1.0', finalize=lambda: None):
        packages.install_package(archive(self.root, files or self.payload), self.folder, version, finalize)

    def test_install_verify_update_remove_preserves_personal_and_optional_files(self):
        self.install()
        (self.folder / 'personal.txt').write_text('keep me')
        (self.folder / 'ffmpeg.exe').write_bytes(b'user provided recording engine')
        packages.verify_package(self.folder)
        self.install({'EnigmaControl.exe': b'new executable', 'Assets/enigma-control.ico': b'new icon'}, '4.2.0')
        packages.verify_package(self.folder)
        self.assertEqual(packages.read_manifest(self.folder)['version'], '4.2.0')
        packages.remove_package(self.folder)
        self.assertEqual((self.folder / 'personal.txt').read_text(), 'keep me')
        self.assertTrue((self.folder / 'ffmpeg.exe').is_file())
        self.assertFalse((self.folder / 'EnigmaControl.exe').exists())

    def test_failed_registration_rolls_back_every_file_and_manifest(self):
        self.install()
        before = {p.relative_to(self.folder).as_posix(): p.read_bytes() for p in self.folder.rglob('*') if p.is_file()}
        def fail():
            raise OSError('registration failed')
        with self.assertRaises(OSError):
            self.install({'EnigmaControl.exe': b'new', 'Assets/enigma-control.ico': b'new icon', 'new.dll': b'new library'}, finalize=fail)
        after = {p.relative_to(self.folder).as_posix(): p.read_bytes() for p in self.folder.rglob('*') if p.is_file()}
        self.assertEqual(before, after)

    def test_copy_failure_does_not_change_existing_installation(self):
        self.install()
        original = (self.folder / 'EnigmaControl.exe').read_bytes()
        with patch.object(packages.shutil, 'copy2', side_effect=OSError('backup unavailable')), self.assertRaises(OSError):
            self.install({'EnigmaControl.exe': b'new', 'Assets/enigma-control.ico': b'new icon'})
        self.assertEqual((self.folder / 'EnigmaControl.exe').read_bytes(), original)

    def test_mid_commit_failure_rolls_back_already_replaced_files(self):
        self.install()
        real = packages.os.replace
        def replace(source, destination):
            if Path(source).name == 'EnigmaControl.exe' and Path(source).parent.name == 'new':
                raise OSError('executable is locked')
            return real(source, destination)
        with patch.object(packages.os, 'replace', side_effect=replace), self.assertRaises(OSError):
            self.install({'EnigmaControl.exe': b'new', 'Assets/enigma-control.ico': b'new icon'})
        packages.verify_package(self.folder)

    def test_missing_and_corrupt_files_fail_full_package_verification(self):
        self.install()
        (self.folder / 'Assets/enigma-control.ico').write_bytes(b'changed icon')
        with self.assertRaises(ValueError):
            packages.verify_package(self.folder)
        (self.folder / 'Assets/enigma-control.ico').unlink()
        with self.assertRaises(FileNotFoundError):
            packages.verify_package(self.folder)

    def test_traversal_absolute_ads_reserved_and_windows_alias_paths_are_rejected(self):
        for name in ('../escape', '/absolute', 'C:/absolute', 'Assets/../../escape', 'file:stream', 'CON.txt', 'Assets/a.', 'Assets/a '):
            with self.subTest(name=name):
                bad = dict(self.payload, **{name: b'bad'})
                with self.assertRaises(ValueError):
                    self.install(bad)
        self.assertFalse(self.folder.exists())
        # Python's ZIP writer normalizes Windows backslashes on this host.
        with self.assertRaises(ValueError):
            packages.relative_file('Assets\\escape')

    def test_case_collisions_are_rejected_before_replacing_files(self):
        bad = dict(self.payload, **{'assets/ENIGMA-CONTROL.ico': b'collision'})
        with self.assertRaises(ValueError):
            self.install(bad)
        self.assertFalse(self.folder.exists())

    def test_archive_cannot_supply_its_own_manifest(self):
        with self.assertRaises(ValueError):
            self.install(dict(self.payload, **{packages.MANIFEST: b'{}'}))

    def test_incomplete_package_is_rejected(self):
        with self.assertRaises(ValueError):
            self.install({'EnigmaControl.exe': b'only exe'})

    def test_manifest_cannot_delete_files_outside_installation(self):
        self.install()
        outside = self.root / 'outside.txt'
        outside.write_text('keep')
        (self.folder / packages.MANIFEST).write_text(json.dumps({'product':'control', 'files': {'../outside.txt':'0'*64}}))
        with self.assertRaises(ValueError):
            packages.remove_package(self.folder)
        self.assertEqual(outside.read_text(), 'keep')

    def test_existing_portable_app_can_be_adopted_but_unrelated_folder_cannot(self):
        self.folder.mkdir()
        (self.folder / 'notes.txt').write_text('keep')
        with self.assertRaises(ValueError):
            self.install()
        (self.folder / 'EnigmaControl.exe').write_bytes(b'portable')
        self.install()
        self.assertEqual((self.folder / 'notes.txt').read_text(), 'keep')

    def test_failed_remove_restores_files_already_staged_for_deletion(self):
        self.install()
        real = packages.os.replace
        def replace(source, destination):
            if Path(source).name == 'enigma-control.ico' and self.folder in Path(source).parents:
                raise PermissionError('icon is locked')
            return real(source, destination)
        with patch.object(packages.os, 'replace', side_effect=replace), self.assertRaises(PermissionError):
            packages.remove_package(self.folder)
        packages.verify_package(self.folder)

    def test_worker_installs_verifies_and_removes_real_package_without_personal_data(self):
        import enigma_hub as hub
        from hashlib import sha256
        product = hub.PRODUCTS[2]
        payload = archive(self.root, self.payload).read_bytes()
        release = dict(tag_name='v4.1.0', assets=[dict(name=product['asset'], size=len(payload),
            digest='sha256:' + sha256(payload).hexdigest(), browser_download_url='https://github.com/' + product['repo'] + '/releases/download/v4.1.0/' + product['asset'])])
        def run(action):
            result = []
            worker = hub.ProductWorker(product, action, self.folder)
            worker.done.connect(lambda *args: result.append(args))
            worker.run()
            self.assertEqual(result[0][2], '')
            return result[0]
        with patch.object(hub, 'APPDATA', self.root / 'hub-profile'), \
                patch.object(hub, 'urlopen', side_effect=[io.BytesIO(json.dumps(release).encode()), io.BytesIO(payload)]), \
                patch.object(hub.hub_control, 'register'), patch.object(hub.hub_control, 'unregister'), \
                patch.object(hub, 'create_shortcuts'), patch.object(hub, 'remove_shortcuts'):
            self.assertEqual(run('install')[1], '4.1.0')
            (self.folder / 'personal.txt').write_text('keep')
            run('verify')
            run('remove')
        self.assertEqual((self.folder / 'personal.txt').read_text(), 'keep')
