"""One-shot health report with upgrade advice."""
import os

from . import __version__
from .journal import Journal, JournalError, SUPPORTED_FORMATS
from .seal import check_seal, seal_path


def diagnose(path, key=None):
    rep = {"tool_version": __version__, "supported_formats": list(SUPPORTED_FORMATS)}
    try:
        j = Journal(path)
    except JournalError as e:
        rep.update(status="unreadable", detail=str(e),
                   advice="upgrade palimpsest to a release that supports this format")
        return rep
    rep["format"] = j.format
    try:
        rep["records"] = j.verify()
        rep["status"] = "healthy"
    except JournalError as e:
        rep.update(status="tampered", detail=str(e))
        return rep
    rep["advice"] = "run `palimpsest migrate` to move to format 2" if j.format < max(SUPPORTED_FORMATS) else "none"
    if os.path.exists(seal_path(path)):
        if key:
            try:
                rep["seal"] = check_seal(path, key)
            except JournalError as e:
                rep.update(status="tampered", seal="FAILED: %s" % e)
        else:
            rep["seal"] = "present (no key supplied)"
    else:
        rep["seal"] = "absent"
    return rep
