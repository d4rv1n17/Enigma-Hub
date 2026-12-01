"""Transactional, manifest-owned application packages (not arbitrary ZIP extraction)."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import tempfile
import zipfile
from hub_safety import reject_reparse

MANIFEST = '.enigma-control-install.json'
MAX_BYTES = 1024 * 1024 * 1024


def relative_file(name):
    if not isinstance(name, str) or not name or '\\' in name:
        raise ValueError('Invalid package path')
    parts = name.split('/')
    reserved = {'con', 'prn', 'aux', 'nul', *(f'com{i}' for i in range(1, 10)), *(f'lpt{i}' for i in range(1, 10))}
    if any(not p or p in ('.', '..') or p.endswith((' ', '.')) or
           any(c in p for c in '<>:"|?*\x00') or p.split('.')[0].casefold() in reserved for p in parts):
        raise ValueError('Unsafe package path')
    if name.casefold() == MANIFEST.casefold():
        raise ValueError('Reserved package path')
    return Path(*parts)


def read_manifest(folder):
    file = Path(folder) / MANIFEST
    reject_reparse(file)
    if not file.exists():
        return None
    if file.stat().st_size > 1024 * 1024:
        raise ValueError('Invalid installed package manifest')
    data = json.loads(file.read_text(encoding='utf-8'))
    if data.get('product') != 'control' or not isinstance(data.get('files'), dict):
        raise ValueError('This folder is not an Enigma Control package')
    for name, digest in data['files'].items():
        relative_file(name)
        if not isinstance(digest, str) or len(digest) != 64 or any(c not in '0123456789abcdef' for c in digest):
            raise ValueError('Invalid installed package hash')
    return data


def install_package(archive, folder, version, finalize=lambda: None):
    folder = Path(folder).absolute()
    reject_reparse(folder)
    previous = read_manifest(folder)
    if folder.exists() and any(folder.iterdir()) and previous is None and not (folder / 'EnigmaControl.exe').is_file():
        raise ValueError('Choose an empty folder or an existing Enigma Control installation')
    folder.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.enigma-control-stage-', dir=folder.parent) as work:
        stage = Path(work) / 'new'
        backup = Path(work) / 'old'
        stage.mkdir()
        files = {}
        with zipfile.ZipFile(archive) as package:
            entries = package.infolist()
            if len(entries) > 2000 or sum(e.file_size for e in entries) > MAX_BYTES:
                raise ValueError('Package is too large')
            if shutil.disk_usage(folder.parent).free < sum(e.file_size for e in entries) * 3 + 16 * 1024 * 1024:
                raise OSError('Not enough free space to stage and back up Enigma Control')
            seen = set()
            for entry in entries:
                name = entry.filename.rstrip('/') if entry.is_dir() else entry.filename
                relative = relative_file(name)
                if stat.S_ISLNK(entry.external_attr >> 16) or entry.flag_bits & 1:
                    raise ValueError('Links and encrypted entries are not supported')
                if entry.is_dir():
                    continue
                if name.casefold() in seen:
                    raise ValueError('Duplicate package path')
                seen.add(name.casefold())
                target = stage / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                digest = hashlib.sha256()
                with package.open(entry) as source, target.open('wb') as out:
                    received = 0
                    while block := source.read(131072):
                        received += len(block)
                        if received > entry.file_size:
                            raise ValueError('Invalid expanded file size')
                        out.write(block)
                        digest.update(block)
                if received != entry.file_size:
                    raise ValueError('Truncated package file')
                files[name] = digest.hexdigest()
        if 'EnigmaControl.exe' not in files or 'Assets/enigma-control.ico' not in files:
            raise ValueError('Enigma Control package is incomplete')
        managed = set(files) | set((previous or {}).get('files', {}))
        for name in managed:
            reject_reparse(folder / relative_file(name))
        backup.mkdir()
        originals = {}
        for name in managed | {MANIFEST}:
            target = folder / name
            reject_reparse(target)
            if target.exists():
                if not target.is_file():
                    raise ValueError('A package file conflicts with a directory')
                copy = backup / name
                copy.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(target, copy)
                originals[name] = copy
        changed = []
        try:
            folder.mkdir(parents=True, exist_ok=True)
            for name in sorted(managed):
                target = folder / name
                target.parent.mkdir(parents=True, exist_ok=True)
                changed.append(name)
                if name in files:
                    os.replace(stage / name, target)
                else:
                    target.unlink(missing_ok=True)
            marker = stage / MANIFEST
            marker.write_text(json.dumps(dict(product='control', version=version, files=files)), encoding='utf-8')
            changed.append(MANIFEST)
            os.replace(marker, folder / MANIFEST)
            finalize()
        except Exception:
            for name in reversed(changed):
                target = folder / name
                if name in originals:
                    os.replace(originals[name], target)
                else:
                    target.unlink(missing_ok=True)
            raise


def verify_package(folder):
    folder = Path(folder)
    manifest = read_manifest(folder)
    if not manifest:
        raise ValueError('Reconnect this portable installation by updating it through Hub first')
    for name, expected in manifest['files'].items():
        file = folder / relative_file(name)
        reject_reparse(file)
        digest = hashlib.sha256()
        with file.open('rb') as stream:
            for block in iter(lambda: stream.read(131072), b''):
                digest.update(block)
        if digest.hexdigest() != expected:
            raise ValueError('Changed package file: ' + name)


def remove_package(folder):
    folder = Path(folder).absolute()
    reject_reparse(folder)
    manifest = read_manifest(folder)
    if not manifest:
        raise ValueError('Update this portable installation through Hub before removing it')
    targets = [folder / relative_file(name) for name in manifest['files']]
    for target in targets:
        reject_reparse(target)
    # Stage removals first: a locked file must not leave half an application.
    with tempfile.TemporaryDirectory(prefix='.enigma-control-remove-', dir=folder.parent) as work:
        moved = []
        try:
            for target in targets + [folder / MANIFEST]:
                if not target.exists():
                    continue
                backup = Path(work) / target.relative_to(folder)
                backup.parent.mkdir(parents=True, exist_ok=True)
                os.replace(target, backup)
                moved.append((backup, target))
        except Exception:
            for backup, target in reversed(moved):
                os.replace(backup, target)
            raise
    for directory in sorted({parent for file in targets for parent in file.parents if folder in parent.parents}, key=lambda p: len(p.parts), reverse=True):
        try:
            directory.rmdir()
        except OSError:
            pass
    try:
        folder.rmdir()
    except OSError:
        pass
