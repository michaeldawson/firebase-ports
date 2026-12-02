#!/usr/bin/env python3
"""Which iOS runtime a leased simulator is made on (0.23.0). Pure.

    python3 test/sim_runtime.py
"""
import importlib.machinery, importlib.util, os, pathlib, sys, tempfile

HM = pathlib.Path(__file__).resolve().parent.parent / "harbormaster"
os.environ["FBPORTS_STATE_DIR"] = tempfile.mkdtemp()
loader = importlib.machinery.SourceFileLoader("harbormaster", str(HM))
spec = importlib.util.spec_from_loader("harbormaster", loader)
hm = importlib.util.module_from_spec(spec); loader.exec_module(hm)

failed = 0
def check(name, ok):
    global failed
    print(("  ok  " if ok else "FAIL  ") + name)
    if not ok:
        failed += 1

R = lambda v, ok=True: {"identifier": "com.apple.CoreSimulator.SimRuntime.iOS-" + v.replace(".", "-"), "version": v, "isAvailable": ok}
check("a pin wins", hm.pick_sim_runtime([R("27.2")], pinned="X") == "X")
check("18.2 when the Mac has it", hm.pick_sim_runtime([R("27.2"), R("18.2")]) == hm.LEGACY_SIM_RUNTIME)
check("else the newest available iOS runtime", hm.pick_sim_runtime([R("26.4"), R("27.2"), R("27.10", ok=False)]) == "com.apple.CoreSimulator.SimRuntime.iOS-27-2")
check("27.10 beats 27.2 by number, not text", hm.pick_sim_runtime([R("27.2"), R("27.10")]) == "com.apple.CoreSimulator.SimRuntime.iOS-27-10")
check("watchOS/tvOS never chosen", hm.pick_sim_runtime([{"identifier": "com.apple.CoreSimulator.SimRuntime.watchOS-12-0", "version": "12.0", "isAvailable": True}]) == hm.LEGACY_SIM_RUNTIME)
check("none at all: the legacy id (the lease says Invalid runtime, as before)", hm.pick_sim_runtime([]) == hm.LEGACY_SIM_RUNTIME)
# 0.23.1: Xcode 27's device-specific runtime (iPhone Duo only) is never the pick for an iPhone 16.
DUO = {"identifier": "com.apple.CoreSimulator.SimRuntime.iOS-27-2-iPhone19-4", "version": "27.2", "isAvailable": True,
       "supportedDeviceTypes": [{"name": "iPhone Duo"}]}
PLAIN = {"identifier": "com.apple.CoreSimulator.SimRuntime.iOS-27-2", "version": "27.2", "isAvailable": True,
         "supportedDeviceTypes": [{"name": "iPhone 16"}, {"name": "iPhone 18 Pro"}]}
check("a device-specific runtime that can't run the device is skipped", hm.pick_sim_runtime([DUO, PLAIN], device="iPhone 16") == PLAIN["identifier"])
check("same version: the plain identifier first, even with no device lists", hm.pick_sim_runtime([{**DUO, "supportedDeviceTypes": []}, {**PLAIN, "supportedDeviceTypes": []}]) == PLAIN["identifier"])
sys.exit(1 if failed else 0)
