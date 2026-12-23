# Cloudlab

Docker Compose configuration for a single Linux laptop. Git tracks the service definitions, image lock, environment template and maintenance scripts. Databases, credentials, music, recovery files and offline images stay local.

[Operations guide](docs/operations.md) · [Tailscale access](docs/tailscale.md) · [Root Compose file](compose.yaml)

## Fresh installation

Use a new clone on an x86-64 Linux host with Docker Engine, Compose, Python 3.11+, Bash, curl, flock and UID/GID 1000. Run these commands from the repository root only on a fresh installation. For an existing lab, use the recovery procedure below to preserve accounts and settings.

```bash
set -e
chmod 700 .
cp .env.example .env
mkdir -p data/{homepage/logs,navidrome,netdata/config} media/{music,movies,shows} recovery backups
cp configs/netdata/netdata.conf data/netdata/config/
./lab update
docker save -o images/core.tar $(cut -d' ' -f1 images/lock)
(cd images && sha256sum core.tar lock > SHA256SUMS)
./lab start
./lab health
```

Set up local admin accounts before allowing network access. Keep the directory private. Netdata uses host networking and needs the loopback setting above.

## Homepage

Open http://127.0.0.1:3000/ on the laptop. For phone access, follow the [Tailscale setup](docs/tailscale.md#homepage). The dashboard runs in daily, media and monitoring profiles. The Navidrome indicator reflects the music service availability. The laptop-only group contains local shortcuts. Dashboard settings live in configs/homepage/ and the container has no Docker socket or application credentials.

## Daily use

- Start or reconcile with `./lab start`. Stop all profiles with `./lab stop`.
- Check with `./lab health` and `./lab status`. Read logs with `docker compose logs --tail 50`.
- Portainer uses https://127.0.0.1:9443 with a local certificate. Port 9000 is local HTTP.
- Netdata uses http://127.0.0.1:19999 and stores its cloud identity locally. Its host monitoring depends on host PID, networking, Linux system mounts and elevated capabilities. Netdata and Portainer have Docker socket access.
- Create the initial Navidrome admin at http://127.0.0.1:4533 and add files under media/music. Navidrome runs as UID/GID 1000 and scans this folder read-only every minute.
- Finish Nginx Proxy Manager setup at http://127.0.0.1:81. Use navidrome and port 4533 with HTTP as the upstream on the media network. Port 80 serves the default page. HTTPS on 4443 goes to 443 and requires a configured hostname and certificate.
- All web listeners start on loopback. After setup, edit .env to bind proxy traffic or music to a specific LAN IPv4 address and run `docker compose up -d`. Keep administration local.
- The local image tags are pinned in stacks/ and checked against images/lock. Updates are manual. Refresh the image archive, lock, scripts and checksums together after changing images.

## Backup and recovery

Run `./lab backup` for a cold backup. It stops the stack, captures the live files, restarts previously running services, appends the offline images and recovery material, and writes a SHA-256 sidecar. Allow space for the entire folder excluding backups/, restores/, data/tailscale/ and .git/. Copy the resulting tar and checksum to private off-host storage. No automatic deletion or schedule is enabled.

To inspect a trusted backup locally, run `./lab restore FILE.tar` using the basename in backups/. The restored files appear under restores/ without replacing live data.

On a compatible host with Docker and Compose, verify the checksum from the archive directory with `sha256sum -c FILE.tar.sha256`. Extract into a new empty private directory using `sudo tar --numeric-owner -xpf FILE.tar -C /absolute/path` to preserve container ownership. Enter the extracted directory and run

```
(cd images && sha256sum -c SHA256SUMS)
docker load -i images/core.tar
./lab start
./lab health
```

Only run one copy of this stack per host. Docker maintains its own runtime, logs, networks and image cache outside this folder. App state lives under data/ and the music library lives under media/music. Host services, system files and Docker itself are prerequisites.

## Upgrade on 2026-12-23

The running versions are Portainer CE 2.45.6, Netdata 2.13.1, Nginx Proxy Manager 2.17.1 and Navidrome 0.66.0. The image bundle in images/ matches these versions.

On the original laptop only, the pre-upgrade files are stored outside Git. For rollback, stop the stack, preserve the current directory, and use a new private directory. Extract recovery/upgrade-20261223/pre-upgrade.tar there with numeric ownership preserved. Copy recovery/upgrade-20261223/images into that directory as images/, verify its checksums, load its core.tar and start Compose there. The snapshot contains the previous databases and configuration. Never use the older Navidrome image with the migrated database.
