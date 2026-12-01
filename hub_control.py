"""Per-user Windows registration for Hub-managed Control packages."""
import os
import re
from pathlib import Path

KEY = r'Software\Microsoft\Windows\CurrentVersion\Uninstall\EnigmaControl'
RUN = r'Software\Microsoft\Windows\CurrentVersion\Run'


def register(folder, version):
    import winreg
    hub_key = r'Software\Microsoft\Windows\CurrentVersion\Uninstall\EnigmaHub'
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, hub_key) as key:
        hub = Path(winreg.QueryValueEx(key, 'InstallLocation')[0]) / 'EnigmaHub.exe'
    if not hub.is_file():
        raise ValueError('Install Enigma Hub before installing Enigma Control')
    exe = Path(folder) / 'EnigmaControl.exe'
    fields = dict(DisplayName='Enigma Control', DisplayVersion=version, Publisher='Enigma Studio',
                  InstallLocation=str(folder), DisplayIcon=str(exe),
                  UninstallString=f'"{hub}" --product control --action remove --product-exe "{exe}"',
                  NoModify=1, NoRepair=1)
    previous = {}
    existed = False
    previous_run = None
    run_changed = False
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN) as key:
            previous_run = winreg.QueryValueEx(key, 'EnigmaControl')
    except FileNotFoundError:
        pass
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, KEY) as key:
            existed = True
            for name in fields:
                try:
                    previous[name] = winreg.QueryValueEx(key, name)
                except FileNotFoundError:
                    pass
    except FileNotFoundError:
        pass

    def undo():
        if run_changed and previous_run is not None:
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, RUN) as key:
                winreg.SetValueEx(key, 'EnigmaControl', 0, previous_run[1], previous_run[0])
        if not existed:
            try:
                winreg.DeleteKey(winreg.HKEY_CURRENT_USER, KEY)
            except FileNotFoundError:
                pass
        else:
            with winreg.CreateKey(winreg.HKEY_CURRENT_USER, KEY) as key:
                for name in fields:
                    if name in previous:
                        value, kind = previous[name]
                        winreg.SetValueEx(key, name, 0, kind, value)
                    else:
                        try:
                            winreg.DeleteValue(key, name)
                        except FileNotFoundError:
                            pass
    try:
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, KEY) as key:
            for name, value in fields.items():
                winreg.SetValueEx(key, name, 0, winreg.REG_DWORD if isinstance(value, int) else winreg.REG_SZ, value)
        if previous_run and isinstance(previous_run[0], str):
            match = re.fullmatch(r'"([^"\r\n]+)"\s+--background', previous_run[0].strip())
            if match and Path(match[1]).name.casefold() == 'enigmacontrol.exe':
                run_changed = True
                with winreg.CreateKey(winreg.HKEY_CURRENT_USER, RUN) as key:
                    winreg.SetValueEx(key, 'EnigmaControl', 0, winreg.REG_SZ, f'"{exe}" --background')
    except Exception:
        undo()
        raise
    return undo


def unregister(folder):
    import winreg
    normalize = lambda value: os.path.normcase(os.path.abspath(value))
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, KEY) as key:
            registered = winreg.QueryValueEx(key, 'InstallLocation')[0]
        if normalize(registered) == normalize(str(folder)):
            winreg.DeleteKey(winreg.HKEY_CURRENT_USER, KEY)
    except FileNotFoundError:
        pass
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN, 0, winreg.KEY_READ | winreg.KEY_SET_VALUE) as key:
            command = winreg.QueryValueEx(key, 'EnigmaControl')[0]
            expected = '"' + str(Path(folder) / 'EnigmaControl.exe') + '"'
            if command.casefold() in (expected.casefold(), (expected + ' --background').casefold()):
                winreg.DeleteValue(key, 'EnigmaControl')
    except FileNotFoundError:
        pass
