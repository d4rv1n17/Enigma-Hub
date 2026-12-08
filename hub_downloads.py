"""Verified resumable downloads; partial data never becomes an installation."""
import hashlib
import json
import os
from pathlib import Path
import re
import threading
import time
from urllib.error import HTTPError
from urllib.request import Request
from hub_safety import reject_reparse


class DownloadCancelled(Exception):
    pass


class DownloadControl:
    def __init__(self):
        self.paused = False
        self.condition = threading.Condition()
        self.waited = 0.0

    def set_paused(self, paused):
        with self.condition:
            self.paused = bool(paused)
            self.condition.notify_all()

    def wait(self, interrupted):
        start = time.monotonic()
        with self.condition:
            while self.paused:
                if interrupted():
                    raise DownloadCancelled()
                self.condition.wait(.15)
        self.waited += time.monotonic() - start
        if interrupted():
            raise DownloadCancelled()


def digest(path, interrupted=lambda: False):
    result = hashlib.sha256()
    with Path(path).open('rb') as source:
        while True:
            if interrupted():
                raise DownloadCancelled()
            block = source.read(256 * 1024)
            if not block:
                return result.hexdigest()
            result.update(block)


def download(url, target, expected, size, opener, control, interrupted, report, version):
    target = Path(target)
    partial = target.with_suffix('.part')
    metadata = partial.with_suffix('.part.json')
    for path in (target.parent, target, partial, metadata):
        reject_reparse(path)
    if not re.fullmatch('[0-9a-f]{64}', expected) or not 0 < size <= 1500 * 1024 * 1024:
        raise ValueError('Invalid download integrity metadata')
    identity = {'url': url, 'sha256': expected, 'size': size}
    if target.is_file() and target.stat().st_size == size and digest(target, interrupted) == expected:
        control.wait(interrupted)
        partial.unlink(missing_ok=True)
        metadata.unlink(missing_ok=True)
        return target
    try:
        saved = json.loads(metadata.read_text()) if metadata.is_file() and metadata.stat().st_size < 16384 else None
    except (OSError, ValueError):
        saved = None
    if saved != identity or (partial.exists() and partial.stat().st_size > size):
        partial.unlink(missing_ok=True)
    metadata.write_text(json.dumps(identity), encoding='utf-8')
    started, last_report, restarted, transferred = time.monotonic(), 0.0, False, 0
    try:
        while True:
            control.wait(interrupted)
            offset = partial.stat().st_size if partial.is_file() else 0
            if offset == size:
                break
            headers = {'User-Agent': 'EnigmaHub/' + version}
            if offset:
                headers['Range'] = f'bytes={offset}-'
            try:
                response = opener(Request(url, headers=headers), timeout=35)
            except HTTPError as error:
                if error.code == 416 and offset and not restarted:
                    error.close()
                    partial.unlink(missing_ok=True)
                    restarted = True
                    continue
                raise
            try:
                with response:
                    status = getattr(response, 'status', 200)
                    if status == 206:
                        match = re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)', str(getattr(response, 'headers', {}).get('Content-Range', '')))
                        if not match or int(match[1]) != offset or int(match[3]) != size or not offset <= int(match[2]) < size:
                            raise ValueError('Invalid resumed download range')
                    elif status == 200:
                        offset = 0  # Range unsupported: safely restart from byte zero.
                    else:
                        raise ValueError('Unexpected download response')
                    received = offset
                    with partial.open('ab' if offset else 'wb') as output:
                        while not control.paused:
                            if interrupted():
                                raise DownloadCancelled()
                            block = response.read(128 * 1024)
                            if not block:
                                break
                            received += len(block)
                            if received > size:
                                raise ValueError('Downloaded file exceeds expected size')
                            output.write(block)
                            transferred += len(block)
                            now = time.monotonic()
                            if now - last_report >= .1 or received == size:
                                speed = max(1, transferred / max(.001, now - started - control.waited))
                                report(received, size, speed, max(0, int((size - received) / speed)))
                                last_report = now
            except OSError:
                if control.paused:
                    continue
                raise
            if control.paused:
                continue
            if not partial.is_file() or partial.stat().st_size != size:
                raise OSError('Download interrupted. Progress is saved; retry to resume.')
            break
        control.wait(interrupted)
        if digest(partial, interrupted) != expected:
            partial.unlink(missing_ok=True)
            metadata.unlink(missing_ok=True)
            raise ValueError('SHA-256 verification failed; installation cancelled')
        control.wait(interrupted)
        os.replace(partial, target)
        metadata.unlink(missing_ok=True)
        return target
    except DownloadCancelled:
        partial.unlink(missing_ok=True)
        metadata.unlink(missing_ok=True)
        raise
    except ValueError:
        partial.unlink(missing_ok=True)
        metadata.unlink(missing_ok=True)
        raise
