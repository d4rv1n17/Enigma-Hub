import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import hub_backups as backups


class BackupTests(unittest.TestCase):
    def test_store_relocation_only_allows_exact_package_and_current_sid(self):
        family = 'EnigmaLocalTest.Cube_abcdefg'
        sid = 'S-1-5-21-111-222-333-1000'
        good = 'D:\\WpSystem\\' + sid + '\\AppData\\Local\\Packages\\' + family + '\\LocalState'
        self.assertEqual(str(backups.relocation_target('\\\\?\\' + good, family, sid)), good)
        for wrong in (good.replace(family, 'Another.App_xyz'), good.replace(sid, 'S-1-5-21-999'),
                      'D:\\Users\\Public', '\\\\server\\WpSystem\\' + sid,
                      good + '\\..\\LocalState', good + '\\Other'):
            with self.subTest(path=wrong), self.assertRaises(ValueError):
                backups.relocation_target(wrong, family, sid)

    def test_redirected_store_profile_uses_checked_physical_target(self):
        import types
        family = 'EnigmaLocalTest.Cube_abcdefg'
        physical = self.root / 'physical'
        with patch.object(backups.Path, 'lstat', return_value=types.SimpleNamespace(st_mode=0, st_file_attributes=0x400)), patch.object(backups, 'reject_reparse') as check, patch.object(backups.os, 'readlink', return_value='windows-managed-target'), patch.object(backups, 'current_user_sid', return_value='S-1-5-21-1000'), patch.object(backups, 'relocation_target', return_value=physical) as resolve:
            result = backups.store_profile(self.root, family, 'EnigmaTimer')
        resolve.assert_called_once_with('windows-managed-target', family, 'S-1-5-21-1000')
        self.assertEqual(result, physical / 'EnigmaTimer')
        self.assertEqual(check.call_args_list[-1].args, (result,))

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.profile = self.root / 'profile'
        self.profile.mkdir()
        self.archive = self.root / 'backups'

    def write(self, name, value):
        (self.profile / name).write_text(json.dumps(value), encoding='utf-8')

    def test_cube_restore_changes_settings_without_reverting_solve_history(self):
        self.write('data.json', {'settings': {'language': 'ru'}, 'sessions': [{'time': 12}], 'training': {'old': 1}})
        snapshot = backups.create(self.archive, 'cube', self.profile, 'website')
        saved = json.loads(snapshot.read_text())
        self.assertNotIn('sessions', saved['files']['data.json']['value'])
        self.write('data.json', {'settings': {'language': 'en'}, 'sessions': [{'time': 10}, {'time': 9}], 'training': {'new': 2}})
        backups.restore(snapshot, self.archive, 'cube', self.profile, 'website')
        restored = json.loads((self.profile / 'data.json').read_text())
        self.assertEqual(restored['settings']['language'], 'ru')
        self.assertEqual(restored['sessions'], [{'time': 10}, {'time': 9}])
        self.assertEqual(restored['training'], {'new': 2})
        self.assertEqual(len(backups.snapshots(self.archive, 'cube', 'website')), 2)

    def test_control_excludes_captures_and_clipboard_vault_and_rotates_only_owned_snapshots(self):
        self.write('settings.json', {'language': 'en'})
        self.write('positions.json', {'x': 3})
        (self.profile / 'clip.dat').write_bytes(b'private clipboard')
        (self.profile / 'Captures').mkdir()
        (self.profile / 'Captures' / 'photo.png').write_bytes(b'private image')
        self.archive.mkdir()
        unrelated = self.archive / 'control-user-file.json'
        unrelated.write_text('{"unrelated":true}')
        for _ in range(12):
            file = backups.create(self.archive, 'control', self.profile, 'website')
        self.assertEqual(set(json.loads(file.read_text())['files']), {'settings.json', 'positions.json'})
        self.assertEqual(len(backups.snapshots(self.archive, 'control', 'website')), 10)
        self.assertTrue(unrelated.is_file())

    def test_restore_rejects_wrong_channel_hash_and_traversal_before_writing(self):
        self.write('settings.json', {'value': 1})
        saved = backups.create(self.archive, 'disk', self.profile, 'website')
        before = (self.profile / 'settings.json').read_bytes()
        with self.assertRaises(ValueError):
            backups.restore(saved, self.archive, 'disk', self.profile, 'another-channel')
        payload = json.loads(saved.read_text())
        payload['files']['../outside.json'] = payload['files'].pop('settings.json')
        saved.write_text(json.dumps(payload))
        with self.assertRaises(ValueError):
            backups.restore(saved, self.archive, 'disk', self.profile, 'website')
        self.assertEqual((self.profile / 'settings.json').read_bytes(), before)
        self.assertFalse((self.root / 'outside.json').exists())
        payload['files']['settings.json'] = payload['files'].pop('../outside.json')
        payload['files']['settings.json']['value'] = {'tampered': True}
        saved.write_text(json.dumps(payload))
        with self.assertRaises(ValueError):
            backups.restore(saved, self.archive, 'disk', self.profile, 'website')

    def test_second_replace_failure_rolls_back_the_first_file(self):
        self.write('settings.json', {'v': 'old'})
        self.write('positions.json', {'v': 'old'})
        saved = backups.create(self.archive, 'control', self.profile, 'website')
        self.write('settings.json', {'v': 'current'})
        self.write('positions.json', {'v': 'current'})
        original = backups.os.replace
        calls = []
        def replace(source, target):
            calls.append(str(target))
            if len(calls) == 2:
                raise OSError('simulated disk failure')
            return original(source, target)
        with patch.object(backups.os, 'replace', side_effect=replace), self.assertRaises(OSError):
            backups.restore(saved, self.archive, 'control', self.profile, 'website')
        for name in ('settings.json', 'positions.json'):
            self.assertEqual(json.loads((self.profile / name).read_text()), {'v': 'current'})
        self.assertEqual(list(self.profile.glob('.hub-restore-*')), [])

    def test_profiles_keep_store_and_website_data_separate(self):
        plain = backups.profiles(self.root / 'roaming', self.root / 'local')
        table = {key: {'family': key + '_test'} for key in ('cube', 'disk', 'control')}
        store = backups.profiles(self.root / 'roaming', self.root / 'local', table)
        self.assertNotEqual(plain['cube'], store['cube'])
        self.assertIn('cube_test', str(store['cube']))
