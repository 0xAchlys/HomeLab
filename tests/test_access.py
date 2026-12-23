"""Offline checks for the isolated Tailscale Compose configuration."""
import json
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Gateway(unittest.TestCase):
    def test_gateway(self):
        config = json.loads(subprocess.check_output(
            ["docker", "compose", "-f", "configs/tailscale/compose.yaml",
             "config", "--format", "json"], cwd=ROOT))
        self.assertEqual(config["name"], "cloudlab-access")
        service = config["services"]["tailscale"]
        self.assertIn("@sha256:", service["image"])
        self.assertIn("--tun=userspace-networking", service["command"])
        self.assertEqual(service["cap_drop"], ["ALL"])
        self.assertTrue(service["read_only"])
        self.assertFalse(service.get("privileged"))
        self.assertFalse(service.get("ports"))
        self.assertEqual([v["source"] for v in service["volumes"]],
                         [str(ROOT / "data/tailscale")])
        self.assertIn("--exclude=./data/tailscale", (ROOT / "scripts/backup").read_text())

    def test_grant_template(self):
        rule = json.loads((ROOT / "configs/tailscale/grant.example.json").read_text())
        self.assertEqual(rule["grants"][0]["ip"], ["tcp:8443"])


if __name__ == "__main__":
    unittest.main()
