"""Bounded JSON settings snapshots; restore only trusted, allowlisted files."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PureWindowsPath
import re
import stat
import uuid
from hub_safety import reject_reparse

MAX_FILE = 4 * 1024 * 1024
MAX_SNAPSHOT = MAX_FILE * 3 + 65536
SPECS = {'cube': {'data.json': ('settings',)},
         'disk': {'settings.json': None},
         'control': {'settings.json': None, 'positions.json': None}}


def current_user_sid():
    """Read the caller's SID from its Windows token, never from a path or input."""
    import ctypes
    from ctypes import wintypes as w
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    api = ctypes.WinDLL('advapi32', use_last_error=True)
    kernel.GetCurrentProcess.restype = w.HANDLE
    kernel.CloseHandle.argtypes = [w.HANDLE]
    kernel.LocalFree.argtypes = [ctypes.c_void_p]
    api.OpenProcessToken.argtypes = [w.HANDLE, w.DWORD, ctypes.POINTER(w.HANDLE)]
    api.GetTokenInformation.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD, ctypes.POINTER(w.DWORD)]
    api.ConvertSidToStringSidW.argtypes = [ctypes.c_void_p, ctypes.POINTER(w.LPWSTR)]
    token, size = w.HANDLE(), w.DWORD()
    if not api.OpenProcessToken(kernel.GetCurrentProcess(), 8, ctypes.byref(token)):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        api.GetTokenInformation(token, 1, None, 0, ctypes.byref(size))
        if not 0 < size.value <= 65536:
            raise OSError('Cannot read current Windows user')
        buffer = ctypes.create_string_buffer(size.value)
        if not api.GetTokenInformation(token, 1, buffer, size, ctypes.byref(size)):
            raise ctypes.WinError(ctypes.get_last_error())
        sid = ctypes.cast(buffer, ctypes.POINTER(ctypes.c_void_p))[0]
        text = w.LPWSTR()
        if not api.ConvertSidToStringSidW(sid, ctypes.byref(text)):
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            return text.value
        finally:
            kernel.LocalFree(ctypes.cast(text, ctypes.c_void_p))
    finally:
        kernel.CloseHandle(token)


def relocation_target(target, family, sid):
    """Only Windows' per-user WpSystem layout for this exact package is allowed."""
    target = str(target)
    for prefix in ('\\\\?\\', '\\??\\'):
        if target.startswith(prefix):
            target = target[len(prefix):]
            break
    path = PureWindowsPath(target)
    expected = ('WpSystem', sid, 'AppData', 'Local', 'Packages', family, 'LocalState')
    if (not re.fullmatch(r'[A-Za-z]:', path.drive) or not path.is_absolute() or
            not re.fullmatch(r'S-1-\d+(?:-\d+)+', sid) or
            tuple(part.casefold() for part in path.parts[1:]) != tuple(part.casefold() for part in expected)):
        raise ValueError('Unrecognised Store data redirection')
    return Path(str(path))


def store_profile(local, family, folder):
    if not re.fullmatch(r'[A-Za-z0-9._-]+', family):
        raise ValueError('Invalid Store package family')
    package = Path(local) / 'Packages' / family
    reject_reparse(package)
    state = package / 'LocalState'
    try:
        info = state.lstat()
    except FileNotFoundError:
        return state / folder
    if stat.S_ISLNK(info.st_mode) or getattr(info, 'st_file_attributes', 0) & 0x400:
        # Windows moves Store LocalState to WpSystem on the selected app-data
        # volume. Resolve this one fixed, validated hop; all physical ancestors
        # and the profile/file itself must still be ordinary directories/files.
        state = relocation_target(os.readlink(state), family, current_user_sid())
    result = state / folder
    reject_reparse(result)
    return result


def profiles(roaming, local, channel=None):
    """channel is the fixed Store product table, never an arbitrary target path."""
    if channel:
        return {key: store_profile(local, channel[key]['family'], folder)
                for key, folder in (('cube', 'EnigmaTimer'), ('disk', 'EnigmaDisk'), ('control', 'EnigmaControl'))}
    return {'cube': Path(roaming) / 'EnigmaTimer', 'disk': Path(local) / 'EnigmaDisk', 'control': Path(local) / 'EnigmaControl'}


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')


def read_json(path, limit=MAX_FILE):
    reject_reparse(path)
    if path.stat().st_size > limit:
        raise ValueError('Settings file is too large for a settings snapshot')
    value = json.loads(path.read_text(encoding='utf-8-sig'))
    if not isinstance(value, dict):
        raise ValueError('Invalid settings object')
    return value


def snapshots(directory, product, channel):
    reject_reparse(Path(directory))
    found = []
    for path in Path(directory).glob(product + '-*.json'):
        try:
            data = read_json(path, MAX_SNAPSHOT)
            if data.get('format') == 'enigma-settings-1' and data.get('product') == product and data.get('channel') == channel and isinstance(data.get('created'), str):
                found.append((path, data))
        except (OSError, ValueError):
            continue
    return sorted(found, key=lambda item: item[1]['created'], reverse=True)


def create(directory, product, profile, channel, reason='manual'):
    spec = SPECS[product]
    directory, profile = Path(directory), Path(profile)
    reject_reparse(directory)
    reject_reparse(profile)
    entries = {}
    for name, projection in spec.items():
        file = profile / name
        reject_reparse(file)
        if not file.is_file():
            continue
        data = read_json(file, 64 * 1024 * 1024 if product == 'cube' else MAX_FILE)
        if projection:
            data = {key: data[key] for key in projection if key in data}
            if not data:
                continue
            if any(not isinstance(value, dict) for value in data.values()):
                raise ValueError('Invalid projected settings object')
        content = canonical(data)
        if len(content) > MAX_FILE:
            raise ValueError('Projected settings are too large')
        entries[name] = {'value': data, 'sha256': hashlib.sha256(content).hexdigest()}
    if not entries:
        return None
    now = datetime.now(timezone.utc).isoformat(timespec='microseconds')
    document = {'format': 'enigma-settings-1', 'product': product, 'channel': channel, 'created': now,
                'reason': reason, 'files': entries}
    directory.mkdir(parents=True, exist_ok=True)
    file = directory / (product + '-' + uuid.uuid4().hex + '.json')
    with file.open('xb') as out:
        out.write(canonical(document))
    for old, _ in snapshots(directory, product, channel)[10:]:
        reject_reparse(old)
        old.unlink(missing_ok=True)
    return file


def restore(snapshot, directory, product, profile, channel):
    snapshot, directory, profile = Path(snapshot), Path(directory), Path(profile)
    reject_reparse(snapshot)
    reject_reparse(profile)
    data = read_json(snapshot, MAX_SNAPSHOT)
    if data.get('format') != 'enigma-settings-1' or data.get('product') != product or data.get('channel') != channel:
        raise ValueError('This snapshot belongs to another application or distribution channel')
    entries = data.get('files')
    if not isinstance(entries, dict) or not entries or set(entries) - set(SPECS[product]):
        raise ValueError('Invalid snapshot file list')
    staged, previous, replaced = {}, {}, []
    # Validate every entry before making a backup or touching a destination.
    prepared = {}
    for name, entry in entries.items():
        if not isinstance(entry, dict) or not isinstance(entry.get('value'), dict) or len(canonical(entry['value'])) > MAX_FILE or hashlib.sha256(canonical(entry['value'])).hexdigest() != entry.get('sha256'):
            raise ValueError('Settings snapshot failed integrity verification')
        target = profile / name
        reject_reparse(target)
        limit = 64 * 1024 * 1024 if product == 'cube' else MAX_FILE
        if target.is_file() and target.stat().st_size > limit:
            raise ValueError('Current settings file is too large to restore safely')
        previous[target] = target.read_bytes() if target.is_file() else None
        projection = SPECS[product][name]
        if projection:
            if set(entry['value']) - set(projection) or any(not isinstance(value, dict) for value in entry['value'].values()):
                raise ValueError('Invalid projected settings fields')
            current = read_json(target, limit) if target.is_file() else {}
            current.update(entry['value'])
            prepared[target] = canonical(current)
        else:
            prepared[target] = canonical(entry['value'])
    create(directory, product, profile, channel, 'before-restore')
    profile.mkdir(parents=True, exist_ok=True)
    try:
        for target, content in prepared.items():
            stage = profile / ('.hub-restore-' + uuid.uuid4().hex + '.tmp')
            staged[target] = stage
            with stage.open('xb') as out:
                out.write(content)
        for target, stage in staged.items():
            os.replace(stage, target)
            replaced.append(target)
    except Exception:
        for target in reversed(replaced):
            if previous[target] is None:
                target.unlink(missing_ok=True)
            else:
                rollback = profile / ('.hub-rollback-' + uuid.uuid4().hex + '.tmp')
                rollback.write_bytes(previous[target])
                os.replace(rollback, target)
        raise
    finally:
        for stage in staged.values():
            stage.unlink(missing_ok=True)
