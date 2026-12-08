"""Microsoft Store channel: fixed package discovery and bounded URI hand-offs.

The marker is bundled into Store payloads only. Website builds retain their
existing installer, settings and update behavior.
"""
import ctypes
from functools import lru_cache
import json
import os
from pathlib import Path
import sys
import time
from urllib.parse import parse_qs, urlencode, urlsplit


@lru_cache(maxsize=1)
def configuration():
    root = Path(sys.executable).resolve().parent if getattr(sys, 'frozen', False) else Path(__file__).resolve().parent
    marker = root / 'store-channel.json'
    if not marker.is_file():
        return None
    if marker.stat().st_size > 16384:
        raise ValueError('Invalid Store channel configuration')
    data = json.loads(marker.read_text(encoding='utf-8-sig'))
    if data.get('channel') != 'microsoft-store' or data.get('product') not in ('hub', 'cube', 'disk', 'control'):
        raise ValueError('Invalid Store channel configuration')
    return data


def enabled():
    return configuration() is not None


def product(product_id):
    data = configuration()
    if not data or product_id not in ('hub', 'cube', 'disk', 'control'):
        raise ValueError('Unknown Store product')
    return data['products'][product_id]


def data_folder(name):
    """Use package LocalState explicitly: atomic renames cannot cross VFS layers."""
    data = configuration()
    if not data:
        raise ValueError('Store data folder requested outside Store edition')
    return Path(os.environ['LOCALAPPDATA']) / 'Packages' / product(data['product'])['family'] / 'LocalState' / name


@lru_cache(maxsize=64)
def _installed(family, period):
    if os.name != 'nt':
        return None
    api = ctypes.WinDLL('kernel32', use_last_error=True)
    get = api.GetPackagesByPackageFamily
    get.argtypes = [ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_uint32), ctypes.POINTER(ctypes.c_wchar_p),
                    ctypes.POINTER(ctypes.c_uint32), ctypes.c_wchar_p]
    get.restype = ctypes.c_long
    count, length = ctypes.c_uint32(), ctypes.c_uint32()
    result = get(family, ctypes.byref(count), None, ctypes.byref(length), None)
    if result == 0 and count.value == 0:
        return None
    if result != 122 or not 0 < count.value <= 64 or length.value > 65536:
        raise OSError(result, 'Cannot discover Store packages')
    names = (ctypes.c_wchar_p * count.value)()
    buffer = ctypes.create_unicode_buffer(length.value)
    result = get(family, ctypes.byref(count), names, ctypes.byref(length), buffer)
    if result:
        raise OSError(result, 'Cannot read Store packages')
    full_name = max((names[i] for i in range(count.value)), key=lambda n: tuple(map(int, n.split('_')[1].split('.'))))
    path_api = api.GetPackagePathByFullName
    path_api.argtypes = [ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_uint32), ctypes.c_wchar_p]
    path_api.restype = ctypes.c_long
    size = ctypes.c_uint32()
    if path_api(full_name, ctypes.byref(size), None) != 122 or size.value > 32768:
        raise OSError('Cannot locate Store package')
    path = ctypes.create_unicode_buffer(size.value)
    result = path_api(full_name, ctypes.byref(size), path)
    if result:
        raise OSError(result, 'Cannot locate Store package')
    return dict(folder=Path(path.value) / 'app', version=full_name.split('_')[1])


def installed(product_id):
    return _installed(product(product_id)['family'], int(time.monotonic() // 5))


def open_product(product_id):
    os.startfile('ms-windows-store://pdp/?' + urlencode({'ProductId': product(product_id)['store_id']}))


def open_updates():
    os.startfile('ms-windows-store://downloadsandupdates')


def manage_apps():
    os.startfile('ms-settings:appsfeatures')


def open_hub(product_id, action='open', background=False):
    if product_id not in ('cube', 'disk', 'control') or action not in ('open', 'launch', 'updates'):
        raise ValueError('Invalid Hub request')
    if not installed('hub'):
        open_product('hub')
        return
    query = dict(product=product_id, action=action)
    if background and product_id == 'control' and action == 'launch':
        query['background'] = '1'
    os.startfile(product('hub')['protocol'] + '://request?' + urlencode(query))


def launch_product(product_id, endpoint, ticket, background=False):
    if product_id not in ('cube', 'disk', 'control'):
        raise ValueError('Invalid Store launch')
    query = dict(endpoint=endpoint, ticket=ticket)
    if background and product_id == 'control':
        query['background'] = '1'
    os.startfile(product(product_id)['protocol'] + '://launch?' + urlencode(query))


def _query(arguments, protocol, host, keys):
    matches = [arg for arg in arguments if isinstance(arg, str) and arg.lower().startswith(protocol + ':')]
    if len(matches) != 1:
        return None
    raw = matches[0]
    if len(raw) > 4096 or any(c in raw for c in '\x00\r\n'):
        return None
    try:
        uri = urlsplit(raw)
        if (uri.scheme != protocol or uri.netloc != host or uri.path not in ('', '/') or uri.fragment):
            return None
        data = parse_qs(uri.query, strict_parsing=True, max_num_fields=6)
        if set(data) - keys or any(len(v) != 1 for v in data.values()):
            return None
        result = {k: v[0] for k, v in data.items()}
        if any(any(c in value for c in '\x00\r\n') for value in result.values()):
            return None
        return result
    except ValueError:
        return None


def hub_request(arguments):
    data = _query(arguments, product('hub')['protocol'], 'request', {'product', 'action', 'background'})
    if not data or data.get('product') not in ('cube', 'disk', 'control') or data.get('action') not in ('open', 'launch', 'updates'):
        return None
    return dict(product=data['product'], action=data['action'], exe='',
                background=data.get('background') == '1' and data['product'] == 'control' and data['action'] == 'launch')


def launch_claim(arguments, product_id):
    return _query(arguments, product(product_id)['protocol'], 'launch', {'endpoint', 'ticket', 'background'})
