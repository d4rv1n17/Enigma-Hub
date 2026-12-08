"""User-requested desktop integration. No shell commands or automatic shortcuts."""
import os
from pathlib import Path
import subprocess
import sys

NAMES = {'cube': 'Enigma Cube', 'disk': 'Enigma Disk', 'control': 'Enigma Control'}
COPY = {
    'en': ('Create desktop shortcut', 'Desktop shortcut is ready.', 'Background activity', 'Closing the window keeps Hub in the tray. Open your apps directly; Hub stays out of the way.', 'Windows startup settings', 'Choose whether Hub starts in the tray when you sign in to Windows.', 'Launching…', 'Quit Hub'),
    'ru': ('Ярлык на рабочий стол', 'Ярлык на рабочем столе готов.', 'Работа в фоне', 'При закрытии окна Хаб остаётся в трее. Открывайте приложения напрямую — окно Хаба не появится.', 'Автозагрузка Windows', 'Выберите, запускать ли Хаб в трее при входе в Windows.', 'Запускается…', 'Выйти из Хаба'),
    'ro': ('Scurtătură pe desktop', 'Scurtătura de pe desktop este gata.', 'Activitate în fundal', 'La închiderea ferestrei, Hub rămâne în zona de notificare. Deschideți aplicațiile direct.', 'Pornire cu Windows', 'Alegeți dacă Hub pornește în fundal la conectarea în Windows.', 'Se lansează…', 'Închide Hub'),
    'de': ('Desktopverknüpfung erstellen', 'Die Desktopverknüpfung ist bereit.', 'Hintergrundaktivität', 'Beim Schließen bleibt Hub im Infobereich. Öffnen Sie Ihre Apps direkt, ohne das Hub-Fenster.', 'Windows-Autostart', 'Wählen Sie, ob Hub bei der Windows-Anmeldung im Hintergrund startet.', 'Wird gestartet…', 'Hub beenden'),
    'es': ('Crear acceso en el escritorio', 'El acceso del escritorio está listo.', 'Actividad en segundo plano', 'Al cerrar la ventana, Hub permanece en la bandeja. Abre tus aplicaciones directamente.', 'Inicio de Windows', 'Elige si Hub se inicia en la bandeja al entrar en Windows.', 'Iniciando…', 'Salir de Hub'),
    'fr': ('Raccourci sur le bureau', 'Le raccourci du bureau est prêt.', 'Activité en arrière-plan', 'Fermer la fenêtre laisse Hub dans la zone de notification. Ouvrez vos applications directement.', 'Démarrage de Windows', 'Choisissez si Hub démarre en arrière-plan à la connexion Windows.', 'Démarrage…', 'Quitter Hub'),
}


def text(language, index):
    return COPY.get(language, COPY['en'])[index]


def ps_quote(value):
    return "'" + str(value).replace("'", "''") + "'"


def create_desktop_shortcut(product_id, executable, icon, family=None):
    """Use the Windows desktop known folder (including OneDrive redirection).

    Store links activate the package through Explorer, so Windows resolves the
    current version. Website links use the actual installed executable.
    Existing links are left intact; unrelated user links are never overwritten.
    """
    name = NAMES[product_id]
    executable, icon = Path(executable), Path(icon)
    if not family and not executable.is_file():
        raise FileNotFoundError(executable)
    target = str(Path(os.environ.get('WINDIR', r'C:\Windows')) / 'explorer.exe') if family else str(executable)
    arguments = 'shell:AppsFolder\\' + family + '!Enigma' + product_id.title() if family else ''
    script = "$ErrorActionPreference='Stop'; $desktop=[Environment]::GetFolderPath('DesktopDirectory'); "
    script += "if (!$desktop) { throw 'Desktop folder is unavailable' }; "
    script += '$path=Join-Path $desktop ' + ps_quote(name + '.lnk') + '; '
    script += "$shell=New-Object -ComObject WScript.Shell; "
    script += "if (Test-Path -LiteralPath $path) { $old=$shell.CreateShortcut($path); "
    script += 'if ($old.TargetPath -eq ' + ps_quote(target) + ' -and $old.Arguments -eq ' + ps_quote(arguments)
    script += ") { exit 0 }; throw 'A different shortcut with this name already exists on your desktop.' }; "
    script += "$link=$shell.CreateShortcut($path); "
    script += '$link.TargetPath=' + ps_quote(target) + '; $link.Arguments=' + ps_quote(arguments) + '; '
    script += '$link.IconLocation=' + ps_quote(str(icon) + ',0') + '; '
    if not family:
        script += '$link.WorkingDirectory=' + ps_quote(executable.parent) + '; '
    script += '$link.Description=' + ps_quote(name) + '; $link.Save()'
    result = subprocess.run(['powershell.exe', '-NoProfile', '-NonInteractive', '-Command', script],
                            capture_output=True, text=True, timeout=15,
                            creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    if result.returncode:
        raise OSError(result.stderr.strip() or 'Windows could not create the shortcut.')


def startup_command():
    return subprocess.list2cmdline(([sys.executable] if getattr(sys, 'frozen', False)
                                   else [sys.executable, str(Path(__file__).with_name('enigma_hub.py'))]) + ['--background'])


def startup_enabled():
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows\CurrentVersion\Run') as key:
            return winreg.QueryValueEx(key, 'Enigma Hub')[0] == startup_command()
    except OSError:
        return False


def set_startup(enabled):
    import winreg
    with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows\CurrentVersion\Run', 0, winreg.KEY_SET_VALUE) as key:
        if enabled:
            winreg.SetValueEx(key, 'Enigma Hub', 0, winreg.REG_SZ, startup_command())
        else:
            try:
                winreg.DeleteValue(key, 'Enigma Hub')
            except FileNotFoundError:
                pass


def remove_startup_for(executable):
    """An uninstaller may remove only its own launch entry."""
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows\CurrentVersion\Run',
                            0, winreg.KEY_QUERY_VALUE | winreg.KEY_SET_VALUE) as key:
            command = winreg.QueryValueEx(key, 'Enigma Hub')[0]
            if command.casefold() == subprocess.list2cmdline([str(executable), '--background']).casefold():
                winreg.DeleteValue(key, 'Enigma Hub')
    except FileNotFoundError:
        pass
