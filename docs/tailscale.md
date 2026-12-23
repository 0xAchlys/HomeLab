# Native Tailscale on Arch Linux

Use the native service to connect the laptop itself to the tailnet. The laptop must be awake. Docker runs the media backend. Tailscale Serve forwards TCP 4533 to Navidrome on 127.0.0.1:4533 and terminates private HTTPS on 8443. Raw HTTP on 4533 travels inside the encrypted tailnet but lacks browser TLS. Prefer HTTPS where MagicDNS works. No Funnel or subnet routing is required.

## One-time migration from the existing Docker gateway

Run these commands personally in a terminal on the laptop. The second command expects the original Docker gateway to be running, an existing Navidrome admin and the current music service in daily, battery or media mode.

```bash
sudo pacman -S --needed tailscale nftables
cd ~/cloudlab
./scripts/migrate-tailscale
./lab tailscale status
```

Review scripts/migrate-tailscale before running it. Run it as the lab owner. It uses sudo for individual host operations. It checks the firewall transaction before stopping the old gateway, preserves any older host identity in data/tailscale/previous-native, and copies the stopped gateway's state and certificates into the protected native directory. Never run both copies of the identity. Keep the original stopped. The migration is one-time and refuses to overwrite an earlier migration.

The system package, /var/lib/tailscale, /run/tailscale and normal systemd runtime files are host-managed. The root-owned /etc/systemd/system/tailscaled.service.d/10-cloudlab.conf is installed from configs/tailscale/10-cloudlab.conf. Its startup rule recreates only the cloudlab_ts nftables table. It allows established replies and new TCP connections to 3000, 4533 and 8443 on tailscale0 and drops other inbound traffic on that interface. Tailnet access rules still apply. The example grant is a fragment, and broader existing grants can allow other users. No control-plane policy is changed by the migration.

## Homepage

Set TAILSCALE_IP in the private .env file to the result of `tailscale ip -4`. Run `./lab start homepage`, then `./scripts/enable-homepage` from the laptop as the lab owner. The script prompts for sudo to install and apply the dedicated firewall rules and add a persistent TCP 3000 forward without restarting Tailscale. Check `./lab tailscale status` and open http://YOUR-TAILSCALE-IP:3000/ from a connected device.

Homepage has no sign-in. Anyone granted access to TCP 3000 on the tailnet can see its links. Keep the tailnet policy restricted to trusted devices. The administration links use the visiting device's loopback address and only work on the laptop. The Navidrome link uses the Tailscale IP. Reserve local port 3000 even while Homepage is stopped. Run `sudo tailscale serve --tcp=3000 off` before reusing that port for a different app.

## DNS and access

The laptop has an immutable /etc/resolv.conf. The native setup leaves DNS management off. Use the Tailscale IP directly on the laptop and phone. HTTPS requires the certificate hostname and a client that resolves MagicDNS. The CLI verifies TLS with an explicit address, independently of DNS. Do not bypass certificate warnings.

## Operation

- Run `./lab tailscale status` for the current IP and private URLs. Test access separately from a second device with Tailscale connected. On the laptop, http://127.0.0.1:4533/app/ works even without a VPN.
- Use `tailscale status` and `tailscale serve status` for diagnostics. Avoid sharing their output publicly.
- `./lab tailscale start`, `stop`, `login`, `serve` and `disable` print the relevant sudo commands for the owner to run. No permanent operator delegation is needed.
- The service persists across profile changes. The routes require Navidrome running and port 4533 reserved for it. Keep MUSIC_IP set to 127.0.0.1.
- Keep machine state out of Git and backups. On a fresh machine install the host package, review and install the firewall drop-in, start the daemon, authorize a new identity, and configure the Serve routes. Do not reuse another live device's state.
- If the migration fails, inspect `systemctl status tailscaled` and `sudo journalctl -u tailscaled -n 30` locally. Do not retry the migration after it has moved state. Fix the failed step. Before reverting to Docker, stop and disable the native daemon and ensure that the tailnet policy restricts access. The legacy userspace gateway shares host networking and can forward other loopback ports. Never start it alongside the native service.
