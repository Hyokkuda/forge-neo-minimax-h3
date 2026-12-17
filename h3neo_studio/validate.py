"""Read-only SafeTensors checks. No tensor payloads are loaded."""
from pathlib import Path
import json
import struct
import sys


def check_size(path):
    actual = path.stat().st_size
    with path.open('rb') as stream:
        prefix = stream.read(8)
        if len(prefix) != 8:
            raise ValueError('Missing header length')
        length, = struct.unpack('<Q', prefix)
        if not 2 <= length <= min(actual - 8, 100_000_000):
            raise ValueError('Incomplete or invalid header')
        header = json.loads(stream.read(length))
    spans = []
    for key, item in header.items():
        if key == '__metadata__':
            continue
        start, end = item['data_offsets']
        if type(start) is not int or type(end) is not int or not 0 <= start <= end:
            raise ValueError('Invalid offsets for '+key)
        spans.append((start, end))
    if not spans:
        raise ValueError('No tensors in header')
    cursor = 0
    for start,end in sorted(spans):
        if start != cursor:
            raise ValueError(f'Gap or overlap in tensor offsets at byte {cursor:,}')
        cursor = end
    expected = 8 + length + cursor
    if actual != expected:
        reason = 'missing' if actual < expected else 'extra'
        raise ValueError(f'{abs(expected-actual):,} {reason} bytes. Expected {expected:,}, found {actual:,}.')
    return actual


def validate(pairs, opener=None):
    if opener is None:
        from safetensors import safe_open as opener
    errors = []
    report = []
    for role, source in pairs:
        path = Path(source)
        if path.suffix.lower() != '.safetensors':
            continue
        try:
            size = check_size(path)
            with opener(str(path), framework='pt', device='cpu'):
                pass
            line = f'OK • {role} • {path.name} ({size:,} bytes)'
        except Exception as exc:
            line = f'FAILED • {role} • {path}\n{exc}'
            errors.append(line)
        report.append(line)
        print('[MiniMax H3]', line)
    if errors:
        raise ValueError('\n'.join(errors)+'\nCheck download completion and compare the SHA256 with the source before replacing any files.')
    return report


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[3]/'models'
    files = [Path(x) for x in sys.argv[1:]]
    if not files:
        from catalog import family
        files = [p for folder in ('text_encoder','VAE') for p in (root/folder).rglob('*.safetensors') if family(p.relative_to(root/folder))]
    if not files:
        sys.exit('No MMH3 files found. Drag files onto Check-H3.cmd or use the H3 tab.')
    try:
        validate([('Model',p) for p in files])
    except ValueError:
        sys.exit(1)
