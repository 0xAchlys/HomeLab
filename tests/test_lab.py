"""Read-only checks by default. --live changes profiles and finishes in daily."""
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
LIVE = "--live" in sys.argv
if LIVE:
    sys.argv.remove("--live")

MODES = {
    "daily": {"homepage", "proxy", "navidrome", "netdata", "portainer"},
    "battery": {"navidrome"},
    "media": {"homepage", "proxy", "navidrome"},
    "monitoring": {"homepage", "netdata", "portainer"},
    "security": {"netdata"},
}


def output(*args, **env):
    return subprocess.check_output(args, cwd=ROOT, text=True, env={**os.environ, **env})


class Cloudlab(unittest.TestCase):
    def test_profiles(self):
        for mode, expected in MODES.items():
            config = json.loads(output("docker", "compose", "config", "--format", "json",
                                       COMPOSE_PROFILES=mode))
            self.assertEqual(set(config["services"]), expected)

    def test_storage_and_limits(self):
        services = json.loads(output("docker", "compose", "--profile", "*", "config",
                                     "--format", "json"))["services"]
        lock = dict(line.split() for line in (ROOT / "images/lock").read_text().splitlines())
        self.assertEqual(set(lock), {s["image"] for s in services.values()})
        for spec in services.values():
            self.assertGreater(int(spec["mem_limit"]), 0)
            self.assertGreater(float(spec["cpus"]), 0)
            self.assertEqual(spec["logging"]["driver"], "local")
            for mount in spec["volumes"]:
                self.assertEqual(mount["type"], "bind")
                if not mount.get("read_only") and mount["source"] != "/var/run/docker.sock":
                    self.assertTrue(Path(mount["source"]).is_relative_to(ROOT / "data"))
        music = next(m for m in services["navidrome"]["volumes"] if m["target"] == "/music")
        self.assertEqual(music["source"], str(ROOT / "media/music"))
        self.assertTrue(music["read_only"])

    def test_homepage(self):
        spec = json.loads(output("docker", "compose", "--profile", "*", "config",
                                 "--format", "json", TAILSCALE_IP="100.64.0.7"))["services"]["homepage"]
        self.assertEqual(spec["user"], "1000:1000")
        self.assertEqual([p["host_ip"] for p in spec["ports"]], ["127.0.0.1"])
        self.assertEqual(spec["ports"][0]["published"], "3000")
        self.assertFalse(any("docker.sock" in m["source"] for m in spec["volumes"]))
        hosts = spec["environment"]["HOMEPAGE_ALLOWED_HOSTS"].split(",")
        self.assertNotIn("*", hosts)
        self.assertIn("100.64.0.7:3000", hosts)
        self.assertEqual(spec["environment"]["HOMEPAGE_VAR_LAB_IP"], "100.64.0.7")
        subprocess.check_call(["bash", "-n", ROOT / "scripts/enable-homepage"])

    def test_invalid_arguments(self):
        for args in (("mode", "unknown"), ("stop", "--all"), ("start", "artex-pg"),
                     ("restore", "../archive.tar")):
            result = subprocess.run(["./lab", *args], cwd=ROOT, capture_output=True)
            self.assertNotEqual(result.returncode, 0)

    @unittest.skipUnless(LIVE, "requires --live")
    def test_live_modes(self):
        self.addCleanup(subprocess.check_call, ["./lab", "mode", "daily"], cwd=ROOT)
        for mode in ("monitoring", "security", "battery", "media", "daily"):
            subprocess.check_call(["./lab", "mode", mode], cwd=ROOT)
            active = output("docker", "compose", "--profile", "*", "ps",
                            "--status", "running", "--services")
            self.assertEqual(set(active.split()), MODES[mode])
            self.assertEqual(output("./lab", "mode").split()[0], mode)


if __name__ == "__main__":
    unittest.main()
