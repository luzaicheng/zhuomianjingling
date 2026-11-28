import os
import sys
import io

if getattr(sys, "frozen", False):
    os.chdir(os.path.dirname(sys.executable))

    for name in ("stdout", "stderr"):
        stream = getattr(sys, name, None)
        try:
            if stream is not None and hasattr(stream, "reconfigure"):
                stream.reconfigure(encoding="utf-8", errors="replace")
            elif stream is None:
                setattr(sys, name, open(os.devnull, "w", encoding="utf-8"))
        except Exception:
            try:
                setattr(sys, name, open(os.devnull, "w", encoding="utf-8"))
            except Exception:
                pass
