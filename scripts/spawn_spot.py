#!/usr/bin/env python3
"""Spawn the SpotMicro model into Gazebo with URI patching.

The legacy SpotMicro URDF uses package://mini_ros/stl/... mesh paths.
This helper rewrites those references to absolute file:// URIs so the
model can be spawned directly from this ROS2 workspace without requiring
the old ROS1 package to be installed.
"""

import argparse
import os
import re
import subprocess
import sys
import tempfile
import time


def spawn_spot(world: str, model_file: str, name: str = "spot_micro",
               retries: int = 5, x: float = 1.5, y: float = 0.0, z: float = 0.26):

    sdf_path = model_file

    with open(model_file, "r", encoding="utf-8") as handle:
        urdf_content = handle.read()

    stl_root = os.path.abspath(os.path.join(os.path.dirname(model_file), "..", "stl"))
    patched = re.sub(
        r"package://mini_ros/stl/",
        f"file://{stl_root}/",
        urdf_content,
    )

    legacy_control_block = """  <gazebo>
    <plugin filename=\"libgazebo_ros_control.so\" name=\"gazebo_ros_control\">
      <legacyModeNS>true</legacyModeNS>
    </plugin>
  </gazebo>
"""
    patched = patched.replace(legacy_control_block, "")

    if patched == urdf_content:
        print("[spawn_spot] WARNING: mesh URI pattern not found in URDF", flush=True)
    else:
        print(f"[spawn_spot] Patched mesh URIs -> file://{stl_root}/", flush=True)

    if "libgazebo_ros_control.so" in patched:
        print("[spawn_spot] WARNING: legacy gazebo_ros_control plugin text still present after patching", flush=True)
    else:
        print("[spawn_spot] Removed legacy gazebo_ros_control plugin from spawned URDF", flush=True)

    tmp = tempfile.NamedTemporaryFile(suffix=".urdf", delete=False, mode="w", encoding="utf-8")
    tmp.write(patched)
    tmp.flush()
    sdf_path = tmp.name

    for attempt in range(1, retries + 1):
        print(f"[spawn_spot] Attempt {attempt}/{retries}: spawning '{name}' into world '{world}'...", flush=True)

        cmd = [
            "ros2", "run", "ros_gz_sim", "create",
            "-world", world,
            "-name", name,
            "-file", sdf_path,
            "-x", str(x), "-y", str(y), "-z", str(z),
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            if result.stdout:
                print(f"[spawn_spot] stdout: {result.stdout}", flush=True)
            if result.stderr:
                print(f"[spawn_spot] stderr: {result.stderr}", flush=True)

            if result.returncode == 0:
                print(f"[spawn_spot] SUCCESS: '{name}' spawned into '{world}'", flush=True)
                return True

            print(f"[spawn_spot] Attempt {attempt} failed (return code {result.returncode})", flush=True)

        except subprocess.TimeoutExpired:
            print(f"[spawn_spot] Attempt {attempt} timed out", flush=True)
        except Exception as exc:
            print(f"[spawn_spot] Attempt {attempt} error: {exc}", flush=True)

        if attempt < retries:
            print("[spawn_spot] Waiting 1 s before retry...", flush=True)
            time.sleep(1.0)

    print(f"[spawn_spot] FAILED: could not spawn '{name}' after {retries} attempts", flush=True)
    return False


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Spawn SpotMicro into Gazebo world")
    parser.add_argument("-world", default="empty", help="World name")
    parser.add_argument("-file", required=True, help="URDF file path")
    parser.add_argument("-name", default="spot_micro", help="Entity name")
    parser.add_argument("-retries", type=int, default=5, help="Spawn attempts")
    parser.add_argument("-x", type=float, default=1.5, help="Spawn x position")
    parser.add_argument("-y", type=float, default=0.0, help="Spawn y position")
    parser.add_argument("-z", type=float, default=0.26, help="Spawn z position")
    args = parser.parse_args()

    success = spawn_spot(
        world=args.world,
        model_file=args.file,
        name=args.name,
        retries=args.retries,
        x=args.x,
        y=args.y,
        z=args.z,
    )
    sys.exit(0 if success else 1)