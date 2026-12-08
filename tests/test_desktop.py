"""Desktop link targets and startup handling without modifying the user's system."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
import hub_desktop as desktop


class DesktopTests(unittest.TestCase):
    @unittest.skipUnless(sys.platform == 'win32', 'Windows shortcut integration')
    def test_actual_shortcut_creation_is_idempotent_in_isolated_folder(self):
        original_run = subprocess.run
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "Enigma's apps"
            root.mkdir()
            # Runner TEMP may contain an 8.3 name (RUNNER~1), while WScript
            # returns the long path. Compare the same canonical fixture path.
            root = root.resolve()
            executable = root / 'EnigmaCube.exe'
            executable.write_bytes(b'fixture; never executed')
            def isolated_run(args, **kwargs):
                isolated = list(args)
                isolated[-1] = isolated[-1].replace("[Environment]::GetFolderPath('DesktopDirectory')", desktop.ps_quote(root))
                return original_run(isolated, **kwargs)
            with patch.object(desktop.subprocess, 'run', side_effect=isolated_run):
                desktop.create_desktop_shortcut('cube', executable, executable)
                link = root / 'Enigma Cube.lnk'
                before = link.read_bytes()
                desktop.create_desktop_shortcut('cube', executable, executable)
                self.assertEqual(link.read_bytes(), before)
            self.assertEqual(len(list(root.glob('*.lnk'))), 1)

    def test_store_link_uses_stable_package_identity_not_versioned_executable(self):
        with patch.object(desktop.subprocess, 'run', return_value=Mock(returncode=0)) as run:
            desktop.create_desktop_shortcut('disk', Path('missing.exe'), Path("D:/Icons/Enigma's Disk.ico"), 'Enigma.Disk_family')
        args = run.call_args.args[0]
        self.assertEqual(args[:4], ['powershell.exe', '-NoProfile', '-NonInteractive', '-Command'])
        self.assertIn('shell:AppsFolder\\Enigma.Disk_family!EnigmaDisk', args[4])
        self.assertIn("Enigma''s Disk.ico", args[4])
        self.assertIn("GetFolderPath('DesktopDirectory')", args[4])
        self.assertIn('$old.TargetPath -eq', args[4])
        self.assertNotIn('Remove-Item', args[4])

    def test_website_link_checks_installed_file_before_calling_windows(self):
        with patch.object(desktop.subprocess, 'run') as run:
            with self.assertRaises(FileNotFoundError):
                desktop.create_desktop_shortcut('cube', Path('missing.exe'), Path('icon.ico'))
            run.assert_not_called()

    def test_windows_failure_is_reported(self):
        with patch.object(desktop.subprocess, 'run', return_value=Mock(returncode=1, stderr='Desktop is unavailable')):
            with self.assertRaisesRegex(OSError, 'Desktop is unavailable'):
                desktop.create_desktop_shortcut('control', Path('unused.exe'), Path('icon.ico'), 'Control_family')

    def test_startup_command_has_background_flag_and_quotes_paths(self):
        with patch.object(desktop.sys, 'frozen', True, create=True), patch.object(desktop.sys, 'executable', 'D:/Programs/Enigma Hub/EnigmaHub.exe'):
            self.assertEqual(desktop.startup_command(), '"D:/Programs/Enigma Hub/EnigmaHub.exe" --background')

    def test_denied_registry_read_does_not_crash_settings(self):
        with patch('winreg.OpenKey', side_effect=PermissionError):
            self.assertFalse(desktop.startup_enabled())

    def test_uninstall_keeps_startup_of_another_hub_installation(self):
        with patch('winreg.OpenKey'), patch('winreg.QueryValueEx', return_value=('"D:/Other/EnigmaHub.exe" --background', 1)), patch('winreg.DeleteValue') as delete:
            desktop.remove_startup_for(Path('D:/This/EnigmaHub.exe'))
            delete.assert_not_called()
