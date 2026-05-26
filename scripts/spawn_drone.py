#!/usr/bin/env python3
"""
Spawn X3 drone model into Gazebo with retry logic.
Patches the controllers.yaml path in the SDF at runtime so the
model.sdf stays portable (no hardcoded absolute paths).
"""
import sys
import re
import time
import tempfile
import subprocess
import argparse


def spawn_drone(world: str, model_file: str, name: str = "x3_drone",
                retries: int = 5, controllers_yaml: str = None):

    sdf_path = model_file

    # ── Patch hardcoded controllers.yaml path ────────────────────
    if controllers_yaml:
        with open(model_file, "r") as f:
            sdf_content = f.read()

        patched = re.sub(
            r"<parameters>[^<]*controllers\.yaml</parameters>",
            f"<parameters>{controllers_yaml}</parameters>",
            sdf_content,
        )

        if patched == sdf_content:
            print("[spawn_drone] WARNING: controllers.yaml pattern not found in SDF — "
                  "check the <parameters> tag in model.sdf", flush=True)
        else:
            print(f"[spawn_drone] Patched controllers.yaml → {controllers_yaml}", flush=True)

        tmp = tempfile.NamedTemporaryFile(suffix=".sdf", delete=False, mode="w")
        tmp.write(patched)
        tmp.flush()
        sdf_path = tmp.name

    # ── Spawn with retries ────────────────────────────────────────
    for attempt in range(1, retries + 1):
        print(f"[spawn_drone] Attempt {attempt}/{retries}: "
              f"spawning '{name}' into world '{world}'...", flush=True)

        cmd = [
            "ros2", "run", "ros_gz_sim", "create",   # use ros_gz_sim (not deprecated)
            "-world", world,
            "-name",  name,
            "-file",  sdf_path,
            "-x", "0.0", "-y", "0.0", "-z", "0.35",
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            if result.stdout:
                print(f"[spawn_drone] stdout: {result.stdout}", flush=True)
            if result.stderr:
                print(f"[spawn_drone] stderr: {result.stderr}", flush=True)

            if result.returncode == 0:
                print(f"[spawn_drone] SUCCESS: '{name}' spawned into '{world}'", flush=True)
                return True
            else:
                print(f"[spawn_drone] Attempt {attempt} failed "
                      f"(return code {result.returncode})", flush=True)

        except subprocess.TimeoutExpired:
            print(f"[spawn_drone] Attempt {attempt} timed out", flush=True)
        except Exception as e:
            print(f"[spawn_drone] Attempt {attempt} error: {e}", flush=True)

        if attempt < retries:
            print("[spawn_drone] Waiting 1 s before retry...", flush=True)
            time.sleep(1.0)

    print(f"[spawn_drone] FAILED: could not spawn '{name}' after {retries} attempts", flush=True)
    return False


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Spawn X3 drone into Gazebo world")
    parser.add_argument("-world",            default="empty",    help="World name")
    parser.add_argument("-file",             required=True,      help="SDF file path")
    parser.add_argument("-name",             default="x3_drone", help="Entity name")
    parser.add_argument("-retries",          type=int, default=5, help="Spawn attempts")
    parser.add_argument("-controllers_yaml", default=None,       help="Absolute path to controllers.yaml")
    args = parser.parse_args()

    success = spawn_drone(
        world=args.world,
        model_file=args.file,
        name=args.name,
        retries=args.retries,
        controllers_yaml=args.controllers_yaml,
    )
    sys.exit(0 if success else 1)