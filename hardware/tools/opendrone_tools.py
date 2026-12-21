"""Put the kicad/ folder of OpenDrone-Tools on sys.path, for board scripts that import its modules.

OpenDrone-Tools (https://github.com/OpenDrone-hw/OpenDrone-Tools) is found at $OPENDRONE_TOOLS, else beside
this repository as in the OpenDrone workspace (OpenDrone/hardware/<board>, OpenDrone/tools).
"""
import os
import sys

ROOT = os.environ.get("OPENDRONE_TOOLS") or os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), *[os.pardir] * 4, "tools"))
KICAD = os.path.join(ROOT, "kicad")
if not os.path.isdir(KICAD):
    sys.exit("OpenDrone-Tools not found at %s: clone it there or set OPENDRONE_TOOLS" % ROOT)
if KICAD not in sys.path:
    sys.path.insert(0, KICAD)
