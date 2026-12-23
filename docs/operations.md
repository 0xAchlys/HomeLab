# Operating Cloudlab

Run `./lab` from the repository or `~/cloudlab/lab` from anywhere. Nothing is installed into your shell or system PATH.

## Profiles

| Mode | Running services | Intended use |
|---|---|---|
| daily | Homepage, Portainer, proxy, Navidrome, Netdata | Normal desktop use |
| battery | Navidrome | Music only |
| media | Homepage, Navidrome, proxy | Playback and proxy configuration |
| monitoring | Homepage, Netdata, Portainer | Diagnostics |
| security | Netdata | Leave memory free for future practice VMs |

`./lab mode` displays the saved mode. `./lab mode media` starts and checks its services, stops other Cloudlab services and records the selection in the private .env file. A failed transition attempts to restore the previous running set. Brief overlap between modes is normal. Use `./lab mode daily` to bring back all five services.

These are manual service selections. Battery mode leaves laptop power settings alone. Security mode provides no VM, firewall or network isolation. The [native Tailscale service](tailscale.md) runs independently. Grafana and Prometheus are future additions.

| Service | Memory ceiling | CPU ceiling in cores |
|---|---:|---:|
| Homepage | 384 MiB | 1 |
| Portainer | 256 MiB | 0.5 |
| Proxy | 384 MiB | 1 |
| Navidrome | 384 MiB | 1.5 |
| Netdata | 768 MiB | 1.5 |

Limits apply per container. Docker allocates RAM on demand. Watch usage during scans or large imports. Docker keeps three 10 MB log files per service. Applications may also maintain their own logs.

## Commands

| Command | Behavior |
|---|---|
| `./lab status` | Show active and stopped containers |
| `./lab resources` | Show container usage, available memory and disk |
| `./lab start [service]` | Start the selected mode or named service |
| `./lab stop [service]` | Stop all Cloudlab containers or one service |
| `./lab restart [service]` | Stop and start the current mode or one service |
| `./lab logs [service]` | Show the last 80 log lines per service |
| `./lab validate` | Verify Compose and local image pins |
| `./lab health [service]` | Probe the saved mode and any extra running services, or one service |
| `./lab update` | Repair missing or mismatched images from the lock and reconcile the selected mode |
| `./lab network status` | List Cloudlab networks |
| `./lab tailscale status` | Check native Homepage and music routes |
| `./lab backup` | Cold backup including images, media and recovery archives |
| `./lab restore FILE.tar` | Verify a trusted local backup by basename and extract to a new private restores/ directory |
| `./lab cleanup` | Preview incomplete backups older than a day. Add `--apply` to delete those only |

Use service names `homepage`, `portainer`, `proxy`, `navidrome` and `netdata`. An intentionally stopped service still expected by the selected profile will fail its health check. Use a smaller mode for persistent changes. Update follows reviewed pins and never selects a newer release automatically. Refresh the offline image archive separately when changing pins. Restore leaves the live stack untouched. Never launch another copy with the same project or container names.

## Layout and tests

The root compose.yaml owns profiles, networks, resource limits and restart behavior. Run Compose at the root. Files in stacks/ are fragments with relative bind paths. configs/ holds safe defaults, data/ holds private state and media/music is the music directory. The original laptop retains a data/music symlink for existing download tools. Local directories for future VMs, ISOs, shared storage and training environments are excluded from Git.

Run `python tests/test_lab.py` for configuration checks. `python tests/test_lab.py --live` interrupts services by cycling through every mode, then restores daily mode. Run this only on a configured host during a maintenance window.
