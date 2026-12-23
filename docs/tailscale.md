# Private music access

The optional cloudlab-access Docker project runs the official Tailscale stable image in userspace. It shares host networking to reach localhost, drops Linux capabilities and uses no TUN device or Docker socket. It depends on Docker and the laptop being awake. This gateway does not provide general host VPN access, Tailscale SSH, exit routing or public Funnel.

## Setup

1. Start daily, battery or media mode. Visit http://127.0.0.1:4533 locally and create the first Navidrome admin.
2. Run `./lab tailscale login` and authorize the cloudlab device in your own tailnet. Tailscale supplies a device name. The private machine identity in data/tailscale/ is excluded from Git and backups. Reauthorize on a fresh restore.
3. Review [MagicDNS and HTTPS](https://tailscale.com/docs/how-to/set-up-https-certificates) in the tailnet DNS settings. HTTPS publishes the device DNS name in public certificate transparency logs. It does not publish the service to the internet.
4. Review [tailnet grants](https://tailscale.com/docs/features/access-control/grants) before serving. The example in configs/tailscale/grant.example.json is a fragment. Replace the source with the intended login and the destination with the gateway Tailscale IP. Merge into the existing policy carefully. Broader grants or ACLs can still allow other users. Do not replace an existing policy with this example.
5. Run `./lab tailscale serve` to enable persistent private HTTPS on TCP 8443. Follow any HTTPS approval prompt. Use `./lab tailscale status` for the URL. It checks the route and local media backend, not end-to-end connectivity.
6. On a second device signed into the same tailnet, test the displayed URL over mobile data. Sign in to Navidrome and use the same URL in a Subsonic client. The laptop itself is not enrolled as a full Tailscale client. Use localhost there.

## Operation

The gateway is independent of the five application profiles. Only Navidrome uses Serve. Other local admin panels stay on loopback. The saved route targets localhost port 4533. Do not reuse that port for another service. When Navidrome stops the route has no backend. Run `./lab tailscale disable` to unpublish it or `./lab tailscale stop` to stop the gateway entirely. Use `./lab tailscale start` to resume the daemon. The saved identity survives normal restarts.

For an offline restore, verify and load the optional gateway image from images/ using `sha256sum -c tailscale.sha256` and `docker load -i tailscale.tar`. The Compose manifest pins the image digest. Do not share the login URL, state directory or raw daemon logs.
