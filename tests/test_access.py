"""Offline checks for native Tailscale and the legacy rollback configuration."""
import json
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Gateway(unittest.TestCase):
    def test_native_guard(self):
        guard = (ROOT / "configs/tailscale/10-cloudlab.conf").read_text()
        self.assertIn('iifname "tailscale0" tcp dport { 3000, 4533, 8443 } accept', guard)
        self.assertIn('iifname "tailscale0" drop', guard)
        self.assertNotIn("flush ruleset", guard)
        self.assertNotIn("/home/", guard)
        script = ROOT / "scripts/migrate-tailscale"
        subprocess.check_call(["bash", "-n", script])
        content = script.read_text()
        self.assertLess(content.index("sudo nft --check"), content.index('}" stop'))
        self.assertLess(content.index('}" stop'), content.index("sudo systemctl enable"))
        for option in ("--tcp=4533 tcp://", "--https=8443 http://"):
            self.assertIn(option + "127.0.0.1:4533", content)

    def test_legacy_gateway(self):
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
        self.assertEqual(rule["grants"][0]["ip"], ["tcp:3000", "tcp:4533", "tcp:8443"])


if __name__ == "__main__":
    unittest.main()
