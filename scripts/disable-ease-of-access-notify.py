"""Make NVDA's Ease of Access notification do nothing in nvda/library.zip.

NVDA calls `easeOfAccess.notify()` when it starts. If NVDA is registered with the Windows Ease of
Access Center, which happens when an installed NVDA exists on the machine, that call writes a
signal to the registry and then simulates Win+U with SendInput. On Windows 11 the Win+U shortcut
opens the Settings app, so every Guidepup run opened Settings in front of the application under
test, and nothing closed it.

The portable NVDA in this repository only exists to be driven by Guidepup. It has no reason to
signal the Ease of Access Center, so `notify` becomes a function that returns right away.

It runs in CI from .github/workflows/update.yml, after each NVDA update. It rewrites compiled
bytecode, so it has to run with the same Python version as NVDA (3.13 for NVDA 2026.3). It stops
with an error if the version does not match, instead of writing bytecode NVDA cannot load:

    python scripts/disable-ease-of-access-notify.py nvda/library.zip
"""

import importlib.util
import os
import sys
import types
import zipfile
import marshal

MODULE = "easeOfAccess.pyc"
PYC_HEADER_SIZE = 16


def main(path: str) -> None:
    archive = zipfile.ZipFile(path)
    raw = archive.read(MODULE)
    if raw[:4] != importlib.util.MAGIC_NUMBER:
        sys.exit(
            f"{MODULE} was compiled by a different Python version than the one running this script "
            f"({sys.version.split()[0]}). Run it with the Python version NVDA ships (see the "
            "setup-python step in .github/workflows/update.yml)."
        )
    header, body = raw[:PYC_HEADER_SIZE], raw[PYC_HEADER_SIZE:]
    module = marshal.loads(body)

    old = [c for c in module.co_consts if isinstance(c, types.CodeType) and c.co_name == "notify"][0]

    if not old.co_names:
        print("easeOfAccess.notify already does nothing")
        return

    namespace: dict = {}
    exec(compile("def notify(signal: int) -> None:\n    return None\n", old.co_filename, "exec"), namespace)
    new = namespace["notify"].__code__.replace(
        co_name=old.co_name,
        co_qualname=old.co_qualname,
        co_filename=old.co_filename,
        co_firstlineno=old.co_firstlineno,
    )
    patched = header + marshal.dumps(
        module.replace(co_consts=tuple(new if c is old else c for c in module.co_consts))
    )

    temporary = path + ".tmp"
    with zipfile.ZipFile(temporary, "w") as out:
        for item in archive.infolist():
            info = zipfile.ZipInfo(item.filename, item.date_time)
            info.compress_type = item.compress_type
            info.external_attr = item.external_attr
            out.writestr(info, patched if item.filename == MODULE else archive.read(item.filename))
    archive.close()
    os.replace(temporary, path)
    print("easeOfAccess.notify now does nothing in", path)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
