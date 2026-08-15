#!/usr/bin/env python3
"""Parse each stylesheet through the real GTK CSS parser and report errors.

This matters because GTK fails soft: an unknown property or a typo silently
drops the remainder of the rule block instead of raising. That is the usual
cause of a theme that looks "half applied", and it is invisible without this
check.

Run in a subprocess per toolkit — GTK3 and GTK4 cannot be imported into the
same interpreter.
"""

import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).parent

WORKER = r"""
import sys, gi
ver, path = sys.argv[1], sys.argv[2]
gi.require_version("Gtk", ver)
from gi.repository import Gtk, Gio

errors = []
prov = Gtk.CssProvider()
prov.connect("parsing-error",
             lambda p, sec, err: errors.append(
                 "line %d: %s" % (sec.get_start_location().lines + 1
                                  if hasattr(sec, "get_start_location")
                                  else sec.get_start_line() + 1,
                                  err.message)))
try:
    if ver == "3.0":
        prov.load_from_path(path)
    else:
        prov.load_from_file(Gio.File.new_for_path(path))
except Exception as e:
    errors.append("load failed: %s" % e)

for e in errors:
    print(e)
sys.exit(1 if errors else 0)
"""


def check(css_path, gtk_ver):
    r = subprocess.run(
        [sys.executable, "-c", WORKER, gtk_ver, str(css_path)],
        capture_output=True, text=True,
    )
    # GTK chatters on stderr about display connections; only stdout carries
    # the parsing-error payload we collected.
    out = [ln for ln in r.stdout.splitlines() if ln.strip()]
    return r.returncode == 0, out


def main():
    targets = [
        ("gtk3.css", "3.0"),
        ("panel.css", "3.0"),
        ("gtk4.css", "4.0"),
    ]
    failed = 0
    for name, ver in targets:
        path = HERE / name
        if not path.exists():
            print(f"SKIP  {name} (not generated)")
            continue
        ok, errs = check(path, ver)
        if ok:
            print(f"PASS  {name:12s} (GTK {ver}) — no parser errors")
        else:
            failed += 1
            print(f"FAIL  {name:12s} (GTK {ver}) — {len(errs)} error(s):")
            for e in errs[:25]:
                print(f"        {e}")
    print()
    print("CSS GATE:", "PASSED" if not failed else f"{failed} FILE(S) WITH ERRORS")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
