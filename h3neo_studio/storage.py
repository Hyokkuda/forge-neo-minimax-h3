"""Private settings live beside Forge's extensions directory, outside any ZIP install."""
import os
from pathlib import Path
import re
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def home(root=ROOT):
    parent = root.parent
    if parent.name.casefold() in ('extensions', 'extensions-builtin'):
        parent = parent.parent
    return parent / 'minimax-h3'


def private(name, root=ROOT):
    """Import legacy settings once. A replaced extension never overwrites the user's profile."""
    old, new = root / name, home(root) / name
    if new.exists() or not old.is_file():
        return new
    tmp = None
    try:
        new.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=new.parent, delete=False) as stream:
            tmp = Path(stream.name)
            stream.write(old.read_bytes())
        if not new.exists():
            os.replace(tmp, new)
            print('[MiniMax H3] Migrated', name, 'to', new.parent)
        return new
    except OSError as exc:
        print('[MiniMax H3] Could not migrate', name, 'using the old location for now.', exc)
        return old
    finally:
        if tmp:
            tmp.unlink(missing_ok=True)


def writer_folder(name, suffixes):
    folder = ROOT / name
    if folder.is_dir():
        for item in folder.iterdir():
            if item.suffix.lower() in suffixes and private(Path(name)/item.name) == item:
                return folder
    return home() / name


def resolve_name(saved, choices):
    if not saved or saved in choices:
        return saved or None
    def normal(value):
        return re.sub(r' \[[0-9a-f]{8,64}\]$', '', value.replace(chr(92), '/').casefold())
    key = normal(saved)
    for leaf in (False, True):
        def compare(value):
            return value.rsplit('/', 1)[-1] if leaf else value
        matches = [x for x in choices if compare(normal(x)) == compare(key)]
        if matches:
            return matches[0] if len(matches) == 1 else None
    return None
