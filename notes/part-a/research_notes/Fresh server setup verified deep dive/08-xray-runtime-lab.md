# 08 LAB: Xray install, service, sandbox and updates, tested live

Status: finished 2026-12-22 (run from 10:41 to about 12:25 UTC). All tests listed here were run in this session. What was not done is listed in "Not done, and open points".

Test bed: QEMU (TCG, emulated, no KVM), 2 vCPU, 2 GB RAM. Guest 1: Ubuntu 24.04.5 cloud image of December 2026, kernel 6.8.0-155, systemd 255.4-1ubuntu8.19. Guest 2: Ubuntu 26.04.1 cloud image, kernel 7.0.0-48, systemd 259.9. All timings are emulated and slower than a real VPS. Lab artefacts (not part of Part A): the guests reach GitHub and the Ubuntu archive only through the sandbox HTTPS proxy (extra CA, `https://` apt sources, an apt proxy line, the installer's `-p <proxy>` option), REALITY's `target` is a small local TLS 1.3 server with ALPN, a second Xray runs as the client, test traffic goes to a local web server and a local UDP echo server, and the "public" addresses are dummy-interface addresses from 203.0.113.0/24. The server config has Jerry's shape (VLESS + REALITY + Vision + VLESS Encryption on 443, `tcpcongestion: bbr`, sniffing, Freedom with `finalRules`, `ForceIPv4v6`, two NextDNS entries, no `log` object), plus `allow` rules for the lab destinations. Keys came from `xray x25519`, `xray uuid` and `xray vlessenc`. Jerry was not run.

Labels: "lab-tested" = run here. "verified" = read in the named file. Sources are listed at the end.

## Summary for the report

- **Installer.** `XTLS/Xray-install`, `main` = commit `9d3ad49a3294d4c1d042f1fb6a16360b4d1befd1` (2026-11-17), `install-release.sh` SHA-256 `91fd40e9…ed79609`, unchanged since round 1. `sudo bash install-release.sh install --version v26.11.9` works over non-interactive SSH on Ubuntu 24.04 and 26.04 (exit 0, 71 to 85 s emulated). It never prompts. It runs `apt install unzip` (the only tool missing on both cloud images). Round 1's file table, unit text and "no update timer" are confirmed by test. Xray releases are not signed: pin the script by commit and hash, and the zip by SHA-256 (`b651f7e1…ed95f82` for `Xray-linux-64.zip` v26.11.9).
- **Service.** Exit 23 (bad or unreadable config) is not restarted. Exit 255 (port taken) is restarted, and with stock settings hits the start limit and stays `failed`. The drop-in `StartLimitIntervalSec=0` + `RestartSec=5s` fixes that. `systemctl restart xray` returns 0 even when Xray dies a second later: check `is-active` and the port afterwards. A restart cuts live connections, and the first new connection of each client fails once ("expired ticket", VLESS Encryption 0-RTT).
- **`xray run -test`** catches syntax, unknown protocols, bad keys, missing geodata codes and unreadable files. It does not bind ports, does not contact the target, and ignores unknown keys. A staged file must end in `.json`: `-format json` does not rescue a `.new` name (round 1 error).
- **Sandbox.** Round 1's proposal works as written. A tighter file (D7) brings `systemd-analyze security` from 6.9 MEDIUM to 1.4 OK while TCP, UDP and the REALITY fall-through keep working, on both releases. `PrivateUsers=yes` breaks the bind. `ProcSubset=pid` works but cuts the listen backlog from 4096 to 128. `IPAddressDeny=` for private and link-local ranges works as a second wall (round 1 said not to use it), but must not include `127.0.0.0/8`. `SocketBindDeny=any` needs `SocketBindAllow=udp` on 26.04, or UDP breaks.
- **Capabilities.** `CAP_NET_BIND_SERVICE` alone is enough for REALITY. Then `tcpcongestion: "bbr"` works only if the `tcp_bbr` module is already loaded. Otherwise Xray silently uses `cubic` (one info-level line). Seen again after a real reboot. With the stock capabilities the kernel loads the module by itself.
- **Logging.** With no `log` object (Jerry V1) the access log is off and the journal holds no client address. A `log` object without `"access": "none"` turns the access log on, to the journal. At `info` level, destinations and the addresses of probing clients are logged.
- **Footprint.** About 10 MB private memory at idle (RSS 39 MB, mostly the mapped binary). Under 16 parallel downloads the Go heap stays near 12 MB. The cgroup number rises to about 80 MB because of kernel socket buffers. `GOMEMLIMIT` had no measurable effect.
- **Updates.** Upgrade from v26.10.31: download and hash check happen before the stop, the service was down 14 s (emulated), permissions and the vendor unit are reset, own drop-ins survive, geodata is replaced by the bundled files. `remove` deletes the whole drop-in directory, including the admin's files, and leaves the `xray` user. `update-geodata` installs 172 MB of data that Jerry's config does not need.
- **Listening.** One dual-stack socket `*:443` serves IPv4 and IPv6.

## Corrections to round 1

Errors:

- Round 1 (05, item 5.17, and checklist 8.9) said: test a staged file with `xray run -test -format json -config /usr/local/etc/xray/config.json.new`, because "-format is needed because .new is not a known extension". | Correct: that command fails with exit 23, `main/confloader/external: unsupported config file extension: …/config.json.new`. Without `-format` it fails with `core: Failed to get format of …`. Name the staged file `config.new.json` (tested: `Configuration OK.`) or feed it through `-config stdin:` (tested). | Source: lab-tested on 24.04; `main/confloader/external/external.go` line 62 at v26.11.9 (accepted: `.jsonc .json .yml .yaml .toml .pb .protobuf`).
- Round 1 (05, item 5.14) said: do not use `IPAddressDeny=`, "it would block the proxying itself". | Correct: `IPAddressDeny=10.0.0.0/8 172.16.0.0/12 192.168.0.0/16 169.254.0.0/16` leaves proxying intact and blocks proxied connections to those ranges even when Xray's own rules allow them. Only `127.0.0.0/8` must stay out (the REALITY target is resolved through `127.0.0.53`). | Source: lab-tested on 24.04 and 26.04 (D7).
- Round 1 (05, item 5.15) said: with only `CAP_NET_BIND_SERVICE`, `sockopt.tcpcongestion: "bbr"` "keeps working only while `bbr` is the system default". | Correct: it works whenever the `tcp_bbr` module is loaded, default or not. If the module is not loaded it silently stays on `cubic`. With the stock capabilities the kernel loads the module on demand. | Source: lab-tested on both releases (D8).
- Round 1 (05, item 5.18) said: "If `log.access` and `log.error` are unset, Xray logs to stdout", and treated the access log as on by default. | Correct: with no `log` object at all, the access log is off (`DefaultLogConfig()`: access none, error to stdout at warning). It is on, to stdout, only when a `log` object exists without `"access": "none"`. | Source: `infra/conf/log.go`, `infra/conf/xray.go` at v26.11.9; lab-tested (D5).
- Round 1 (checklist 8.3) said: "logs in `/var/log/xray`". | Correct: the directory is created (`0700 xray:xray`) but stays empty. Xray logs to stdout, so to the journal, unless the config names a file. | Source: lab-tested (D2, D5). Round 1's area file 05 had this right.

Imprecise or unmeasured claims, now measured:

- Round 1 (05, item 5.19) listed two `info:` lines for `check`. | There are three (current, latest release, latest pre-release/release), and it calls `api.github.com` twice without a token. | Source: script lines 825 to 836; first line lab-tested.
- Round 1 (05, item 5.14, and checklist 8.6) said: never `ProcSubset=pid`, because Go reads `/proc/sys/net/core/somaxconn` (own knowledge). | The conclusion holds, the effect is now known: Xray v26.11.9 starts and serves with it, and the listen backlog silently drops from 4096 to 128. | Source: lab-tested on both releases (D7).
- Round 1 (05, item 5.16) proposed `GOMEMLIMIT=256MiB`, `MemoryHigh=384M`, `MemoryMax=512M` as a guess. | Measured: the Go heap stays near 12 MB under a small load and `GOMEMLIMIT=32MiB` changed nothing. The growth under load (to about 80 MB) is kernel socket buffers, which `MemoryHigh=`/`MemoryMax=` count and `GOMEMLIMIT` does not control. | Source: lab-tested (D11).
- Round 1 (05, item 5.13) said the start limit is reached "within a second". | Confirmed with a fast-failing start. With the full config under emulation each attempt took 1.9 s and the limit was not reached, so the outcome depends on start-up speed. The drop-in removes the doubt. | Source: lab-tested (D6, D9).

Round-1 claims that were unverified or untested and are now confirmed (all lab-tested unless noted):

- The whole file table of 5.11 (paths, owners, modes), the unit text, `User=xray`, and "no update timer" (D2). The only timer the script can create is `logrotate@xray.timer`, with `--logrotate` (D12).
- The script works on Ubuntu 26.04 with uutils coreutils and `sudo-rs` (round 1: "not tested here") (D17).
- Exit code 23 for a config error and no restart; exit code 255 for "port taken" with a restart loop that ends in `start-limit-hit`; `RestartSec=100ms`, `StartLimitBurst=5`, `StartLimitIntervalSec=10s` as the defaults in force (D6, D9).
- `xray run -test` does not bind ports and needs read access to the config (D4).
- `PrivateUsers=yes` breaks the bind on 443 (D7). `MemoryDenyWriteExecute=yes` and `SystemCallFilter=@system-service` are fine for this Go binary, even with the kill action (D7).
- REALITY needs only `CAP_NET_BIND_SERVICE` (D8).
- `--version` with the installed version exits 0 without doing anything. `install` puts the bundled geodata back. `remove` deletes the drop-in directory and keeps the `xray` user (D12, D13).
- Xray listens dual-stack by default (D10).
- There is no reload: SIGTERM ends Xray with exit code 0 (and `Restart=on-failure` then does not restart it) (D6).
- `loglevel` and `logLevel` both work (D5).
- The cloud images ship apt lists, so the script's `apt install unzip` worked without `apt-get update`. Round 1's advice to run `apt-get update` first is still right for older images.

## Checklist rows

8.1 | TCP 443 is free before the install: `ss -H -ltn 'sport = :443'` prints nothing | must | once | script | command | lab-tested | `-test` cannot catch a taken port. Xray then exits 255 and loops.
8.2 | Pin the installer by commit `9d3ad49…` and SHA-256 `91fd40e9…`, and the release by `--version v26.11.9` | must | ongoing | script | value (two hashes, one version) | lab-tested | Releases are unsigned. `main` was unchanged on 2026-12-22.
NEW | Store the SHA-256 of the release zip in the tool and check it when using `--local` | rec | ongoing | script | value | verified | `--local` does no hash check. `--version` checks only against the `.dgst` from the same release.
8.3 | Install: `sudo bash install-release.sh install --version v26.11.9` | must | once | script | command | lab-tested | Exit 0 on 24.04 and 26.04. Installs `unzip` with apt. Creates user `xray`, enables and starts the unit with `{}`.
NEW | After the install, check owners and modes with one `stat` call (table in D2) | rec | once | script | command | lab-tested | `0750 root:xray` dir, `0640 root:xray` config, binary `0755 root:root`.
8.4 | Changes only as drop-ins in `/etc/systemd/system/xray.service.d/`, never in `xray.service` or `10-donot_touch_single_conf.conf` | must | once | built-in | file | lab-tested | An upgrade rewrote both vendor files and kept the two own drop-ins.
NEW | Keep the drop-ins in the tool and write them again after `remove` | must | ongoing | script | file | lab-tested | `remove` deletes the whole drop-in directory.
8.5 | Restart drop-in `20-restart.conf`: `[Unit] StartLimitIntervalSec=0`, `[Service] RestartSec=5s` | must | once | built-in | file | lab-tested | Stock settings ended in `Start request repeated too quickly` and `failed`.
NEW | After every `systemctl start` or `restart`, wait 2 to 3 s, then require `systemctl is-active xray` = `active` and a listener on 443 | must | ongoing | script | command | lab-tested | `systemctl restart` returned 0 with a broken config.
8.6 | Sandbox drop-in `30-hardening.conf`, the tested file in D7 | rec | once | built-in | file | lab-tested | 6.9 MEDIUM → 1.4 OK on both releases. No `PrivateUsers`, no `ProcSubset=pid`.
NEW | `IPAddressDeny=` for `10/8`, `172.16/12`, `192.168/16`, `169.254/16` on the unit | rec | once | built-in | file (part of 8.6) | lab-tested | Second wall against reaching the metadata address. Never add `127.0.0.0/8`. Check `/etc/resolv.conf` first on images without the stub resolver.
NEW | `SocketBindAllow=tcp:443`, `SocketBindAllow=udp`, `SocketBindDeny=any` | opt | once | built-in | file (part of 8.6) | lab-tested | Without the `udp` line, UDP relaying breaks on 26.04 but not on 24.04.
8.7 | Capabilities: `CAP_NET_BIND_SERVICE` only | rec | once | built-in | file (part of 8.6) | lab-tested | Enough for REALITY, Vision, UDP. Needs the next row.
NEW | Load `tcp_bbr` at boot (`/etc/modules-load.d/`) when 8.7 is applied and the config sets `tcpcongestion: "bbr"` | must (if 8.7) | once | built-in | file | lab-tested | Otherwise `cubic`, silently. Check: `ss -H -ltni 'sport = :443'` shows `bbr`.
8.8 | Memory guard (`GOMEMLIMIT`, `MemoryHigh`, `MemoryMax`) | opt | once | built-in | nothing | lab-tested | Idle 10 MB, small load about 80 MB cgroup (socket buffers). `GOMEMLIMIT` had no effect. Not needed for one user.
8.9 | Config deploy: upload through stdin to `config.new.json` (`0640 root:xray`), `runuser -u xray -- xray run -test -config …/config.new.json`, backup, `mv` over `config.json`, restart, verify | must | ongoing | script | file + command | lab-tested (test step and permissions); own knowledge (the `mv`) | The staged name must end in `.json`. Exit 0 and `Configuration OK.` = pass, 23 = fail.
8.10 | Logging: write no `log` object, or one with `"access": "none"` and `"loglevel": "warning"` | rec | once | built-in | nothing (or part of the config file) | lab-tested | Jerry V1 writes no `log` object: access log off, no client address in the journal.
NEW | Never set `loglevel` to `info` or `debug` on a server in use, except for a short diagnosis | rec | ongoing | human | nothing | lab-tested | `info` logs every destination and the addresses of probing clients.
8.11 | `sockopt.tcpcongestion: "bbr"` | opt | once | built-in | nothing (already in the config) | lab-tested | Works with stock capabilities (module auto-loads) or with the module loaded.
NEW | Before an upgrade, test the new binary against the live config: unzip to a temp dir, `XRAY_LOCATION_ASSET=<dir> runuser -u xray -- <dir>/xray run -test -config /usr/local/etc/xray/config.json` | rec | ongoing | script | command | lab-tested | 3 s. The service is not touched.
NEW | Upgrade and rollback with `install --version <tag>`; expect a short outage and one failed connection per client | must | ongoing | human decides, script runs | command | lab-tested | 14 s down under emulation. Permissions and vendor unit are reset, drop-ins stay.
NEW | Do not run `update-geodata` for Jerry V1 | opt | once | human | nothing | lab-tested | `geoip:ir` is in the bundled file. The action adds 172 MB and cannot be pinned.
8.12 | Removal: `remove` or `remove --purge`, then `userdel xray` | opt | once | script | command | lab-tested | Both leave the user, the `unzip` package and the journal. `--purge` deletes the config with the private key.
NEW | Firewall: 443 is open on IPv6 too | must | once | human | nothing | lab-tested | Xray listens on `*:443` (dual-stack) by default.

## Details

Where each key question is answered: installer facts, options, exit codes, apt, download check: D1 to D3, D12, D13. Manual alternative: D14. Pinning and signatures: D15. Service behaviour and restart cost: D6, D9. `-test`: D4. Sandbox, `IPAddressDeny=`, `SocketBindAllow=`: D7, D17. File permissions and logs: D2, D5. Capabilities and `bbr`: D8. Footprint: D11. Updates, geodata, rollback: D12. Listening and binding: D10. Hygiene settings from the manual: D16. Install time: D2, D12, D17. Ubuntu 26.04: D17.

### D1. The installer: what was read

- Commit `9d3ad49a3294d4c1d042f1fb6a16360b4d1befd1`, committed 2026-11-17T03:37:59+08:00, title "Stream GeoData updates and unify curl handling across installers (#140)". The two commits before it: `1bce9c3` (2026-11-07, "simplify installers and normalize existing file permissions") and `04e6f3b` (2026-11-01, "Enhance geodata updates and document deferred restarts"). Verified: local `git clone` of `https://github.com/XTLS/Xray-install` made 2026-12-22.
- Pin by commit: `https://raw.githubusercontent.com/XTLS/Xray-install/9d3ad49a3294d4c1d042f1fb6a16360b4d1befd1/install-release.sh`, then check `sha256sum` = `91fd40e9…9609`.
- The script starts with `set -euo pipefail`. It never reads from the terminal (there is no `read` in it), so it cannot hang on a prompt.

Actions and options (verified by reading `judgment_parameters()` and `show_help()`; the ones marked T were also run here):

| Action | Options | What it does |
| --- | --- | --- |
| `install` (default when no action is given) T | `--version <tag>` T, `-f`/`--force`, `--beta`, `-l`/`--local <zip>` T, `--geoip <file>` and `--geosite <file>` (only with `--local`), `-p`/`--proxy <url>` T, `--reinstall`, `--no-update-service`, `--without-geodata` T, `--without-logfiles`, `--logrotate HH:MM:SS` T, `--manually-restart-later` | Install or upgrade. `--version`, `--reinstall`, `--beta` and `--local` exclude each other. `--force` and `--reinstall` cannot be combined with `--manually-restart-later`. |
| `update-geodata` T | `-p`/`--proxy` T | Current name of the geodata action (`install-geodata` is gone and now ends in `unknown option`). Downloads GeoIP full and GeoSite expanded from `XTLS/Xray-rules-dat`, latest release. |
| `remove` T | `--purge` T | See D13. |
| `check` T (first line only) | `-p`/`--proxy` | Prints current, latest release, latest pre-release. Needs `api.github.com`. |
| `help` T | | Works without root. |

Environment variables: `DAT_PATH` (default `/usr/local/share/xray`), `JSON_PATH` (default `/usr/local/etc/xray`), `JSONS_PATH` (switches to multi-file mode with `-confdir`), `check_all_service_files`.

How it decides what to install (read in `main()`):

- `--version <tag>`: no GitHub API call. If that version is already installed and `-f` is not given, it prints one line and exits 0 before touching anything.
- no version option: asks `api.github.com` for the latest release (`--beta`: newest pre-release) and installs only if it is newer than the installed one.
- `--local <zip>`: no network except a possible `apt install unzip`. No version comparison and no hash check. Always installs.

How it treats the service at the end (read in `main()`, the upgrade and fresh cases were run):

- Fresh install, `-f` or `--reinstall`: `systemctl start xray`, `systemctl enable xray`, and a warning (not an error) if the unit is not active one second later.
- Upgrade of an installed Xray: Xray is started again only if it was running before. If it then is not active after one second: `error: Failed to start Xray service.` and exit 1. A stopped service stays stopped.
- `--manually-restart-later`: files are replaced under the running process and nothing is restarted. A red warning tells the admin to restart.

Exit codes: 0 on success and for `help`. 1 for every error (`set -e` plus explicit `exit 1`): not root, bad option, unsupported system, apt failure, download failure, SHA-256 mismatch, `remove` when not installed, failed restart on the upgrade path. The messages start with `error:`.

Package manager calls: `apt -y --no-install-recommends install <pkg>` with all output discarded, only when the tool is missing: `curl` and `unzip` for `install`, `curl` and `gzip` for `update-geodata`, `logrotate` for `--logrotate`. No `apt update` is run. On the Ubuntu 24.04 and 26.04 cloud images only `unzip` is missing (verified in `/home/user/lab/images/*.manifest`, and seen in the tests).

Download check: the zip and `<zip>.dgst` come from `https://github.com/XTLS/Xray-core/releases/download/<tag>/`. The script compares the `SHA2-256=` line of the `.dgst` with `sha256sum` of the zip and stops with `error: SHA256 check failed!` on a mismatch. The curl wrapper adds `-q -L --retry 5 --retry-delay 10 --retry-max-time 60`.

### D2. Fresh install, tested (Ubuntu 24.04)

Command, run as `ssh <alias> "sudo bash ~/lab/install-release.sh install --version v26.11.9 -p http://<lab proxy>"` with no TTY and stdin from `/dev/null`:

- Exit code 0. Wall time 84.8 s (emulated). The `apt` step for `unzip` was finished about 23 s after the start (apt history log); the rest is the 16 MB download through the proxy, unzip and the file work.
- It ran `apt -y --no-install-recommends install unzip` (seen in `/var/log/apt/history.log`). `unzip` is not in the Ubuntu 24.04 or 26.04 cloud image; `curl`, `gzip` and `logrotate` are (verified in `/home/user/lab/images/*.manifest`). The image ships apt lists from the image build day, so this worked without `apt-get update`.
- Output: plain lines plus ANSI colour codes (always, also without a TTY) and curl's progress meter on stderr with carriage returns. Strip them before parsing.
- `Creating group 'xray' with GID 988.` / `Creating user 'xray' (Xray) with UID 988 and GID 988.` The IDs are allocated by `systemd-sysusers` and differ per server.
- `getent passwd xray` → `xray:x:988:988:Xray:/var/empty:/usr/sbin/nologin`. Shadow entry is locked (`!*`). `/var/empty` does not exist on Ubuntu, which is harmless.

What exists after the install (lab-tested with `stat`):

| Path | Mode | Owner:group | Note |
| --- | --- | --- | --- |
| `/usr/local/bin/xray` | 0755 | root:root | 35 MB |
| `/usr/local/share/xray/` | 0755 | xray:xray | |
| `/usr/local/share/xray/geoip.dat` | 0644 | xray:xray | 2.95 MB, from the release zip |
| `/usr/local/share/xray/geosite.dat` | 0644 | xray:xray | 7.76 MB, from the release zip |
| `/usr/local/etc/xray/` | 0750 | root:xray | |
| `/usr/local/etc/xray/config.json` | 0640 | root:xray | content `{}` (3 bytes) |
| `/var/log/xray/` | 0700 | xray:xray | empty |
| `/etc/systemd/system/xray.service` | 0644 | root:root | |
| `/etc/systemd/system/xray@.service` | 0644 | root:root | |
| `/etc/systemd/system/xray.service.d/10-donot_touch_single_conf.conf` | 0644 | root:root | dir is 0755 |
| `/etc/systemd/system/xray@.service.d/10-donot_touch_single_conf.conf` | 0644 | root:root | |
| `/run/xray/` | 0755 | xray:xray | from `RuntimeDirectory=xray`, empty, gone when the unit stops |
| `/etc/systemd/system/multi-user.target.wants/xray.service` | symlink | | from `systemctl enable` |

- After a fresh install the unit is `enabled` and `active`, running the `{}` config. With `{}` it listens on nothing.
- No timer, no cron entry: `systemctl list-timers --all` shows no xray or `logrotate@` timer, `/etc/systemd/system/*.timer` does not exist, root has no crontab.
- `systemctl show xray`: `Type=simple`, `Restart=on-failure`, `RestartUSec=100ms`, `RestartPreventExitStatus=23`, `StartLimitIntervalUSec=10s`, `StartLimitBurst=5`, `TimeoutStopUSec=1min 30s`, `KillMode=control-group`, `UMask=0077`, `LimitNOFILE=1000000`, `LimitNPROC=10000`.

Unit files as written (lab-tested, identical to the script text):

```ini
# /etc/systemd/system/xray.service
[Unit]
Description=Xray Service
Documentation=https://xtls.github.io/
After=network.target nss-lookup.target

[Service]
User=xray
Group=xray
CapabilityBoundingSet=CAP_NET_ADMIN CAP_NET_BIND_SERVICE CAP_NET_RAW
AmbientCapabilities=CAP_NET_ADMIN CAP_NET_BIND_SERVICE CAP_NET_RAW
NoNewPrivileges=yes
UMask=0077
ExecStart=/usr/local/bin/xray run -config /usr/local/etc/xray/config.json
Restart=on-failure
RestartPreventExitStatus=23
LimitNPROC=10000
LimitNOFILE=1000000
RuntimeDirectory=xray
RuntimeDirectoryMode=0755

[Install]
WantedBy=multi-user.target
```

```ini
# /etc/systemd/system/xray.service.d/10-donot_touch_single_conf.conf
# In case you have a good reason to do so, duplicate this file in the same directory and make your customizes there.
# Or all changes you made will be lost!  # Refer: https://www.freedesktop.org/software/systemd/man/systemd.unit.html
[Service]
ExecStart=
ExecStart=/usr/local/bin/xray run -config /usr/local/etc/xray/config.json
```

`xray@.service` is the same unit with `ExecStart=… -config /usr/local/etc/xray/%i.json` and `RuntimeDirectory=xray-%i`; its drop-in sets the same `%i.json` line.

### D3. Installer argument errors and exit codes, tested

| Command | Output | Exit |
| --- | --- | --- |
| `bash install-release.sh install …` as a normal user | `error: You must run this script as root!` | 1 |
| `… frobnicate` | `<script>: unknown option -- -` | 1 |
| `… install remove` | `You can only choose one action.` | 1 |
| `sudo … remove` when Xray is not installed | `error: Xray is not installed.` | 1 |
| `… help` | usage text (works without root) | 0 |
| `sudo … install --version v26.11.9` (fresh) | see D2 | 0 |

### D4. `xray run -test`: what it catches, tested

Run as `sudo runuser -u xray -- /usr/local/bin/xray run -test -config <file>` while the real service was running on port 443.

| Config variant | Exit | Last line |
| --- | --- | --- |
| good config | 0 | `Configuration OK.` |
| same, run as a user who cannot read the file | 23 | `… open /usr/local/etc/xray/config.json: permission denied` |
| JSON cut off in the middle | 23 | `failed to read config file > unexpected EOF` |
| `"protocol": "vles"` | 23 | `unknown config id: vles` |
| `privateKey` = `abc` | 23 | `invalid "privateKey": abc` |
| `decryption` = `garbage` | 23 | `VLESS settings: unsupported "decryption": garbage` |
| `shortIds` removed | 23 | `empty "shortIds"` |
| `serverNames` misspelt as `serverName` with a list value | 23 | `json: cannot unmarshal array into Go struct field …` |
| `geoip:zz` (code not in `geoip.dat`) | 23 | `failed to check code ZZ from geoip.dat > EOF` |
| inbound port already used by another process (22) | 0 | `Configuration OK.` |
| REALITY `target` that nothing answers on | 0 | `Configuration OK.` |
| `listen` set to an address the host does not have | 0 | `Configuration OK.` |
| unknown keys (`"frobnicate": true`, a top-level `"nonsense"` object) | 0 | `Configuration OK.` |
| `tcpcongestion` = `nosuchcc` | 0 | `Configuration OK.` |
| user `id` = `not-a-uuid` | 0 | `Configuration OK.` |

So `-test` parses the file, builds every inbound and outbound object, and loads the geodata that the rules name. It does not open sockets (it passed while port 443 was held by the running service), does not contact the target, and ignores unknown keys. It needs read access to the config, so run it as `xray` to test permissions as well.

The name of the file matters (lab-tested on 24.04):

| Command (as `xray`) | Exit | Last line |
| --- | --- | --- |
| `xray run -test -config /usr/local/etc/xray/config.json.new` | 23 | `core: Failed to get format of /usr/local/etc/xray/config.json.new` |
| `xray run -test -format json -config /usr/local/etc/xray/config.json.new` | 23 | `main/confloader/external: unsupported config file extension: /usr/local/etc/xray/config.json.new` |
| `xray run -test -config /usr/local/etc/xray/config.new.json` | 0 | `Configuration OK.` |
| `xray run -test -config stdin: < file` (root opens the file) | 0 | `Configuration OK.` |

The loader accepts only `.jsonc`, `.json`, `.yml`, `.yaml`, `.toml`, `.pb` and `.protobuf` (`main/confloader/external/external.go` at v26.11.9). Exit codes come from `main/run.go`: 23 when the config cannot be loaded or built, 0 after `Configuration OK.`, and `os.Exit(-1)` (seen as 255) when the server fails to start.

Corrected deploy sequence (replaces step 2 and 3 of round 1's item 5.17; the test step and the permissions were run here, the `mv` and the upload are standard commands and were not timed):

```sh
# 1. upload through stdin, never on the command line
ssh <alias> 'sudo sh -c "umask 027; cat > /usr/local/etc/xray/config.new.json && chown root:xray /usr/local/etc/xray/config.new.json && chmod 0640 /usr/local/etc/xray/config.new.json"' < config.json
# 2. test as the service user: expect exit 0 and "Configuration OK."
ssh <alias> 'sudo runuser -u xray -- /usr/local/bin/xray run -test -config /usr/local/etc/xray/config.new.json'
# 3. backup, atomic swap, restart
ssh <alias> 'sudo cp -p /usr/local/etc/xray/config.json /usr/local/etc/xray/config.json.bak && sudo mv -f /usr/local/etc/xray/config.new.json /usr/local/etc/xray/config.json && sudo systemctl restart xray'
# 4. verify after 3 s: both must hold
ssh <alias> 'sleep 3; systemctl is-active xray && sudo ss -H -ltnp "sport = :443" | grep -c xray'
```

In single-file mode the service reads only `config.json`, so a second `*.json` file in the directory is ignored by Xray. The installer does re-apply `0640 root:xray` to every `*.json` there on an upgrade, which is the wanted mode anyway. The `.bak` file keeps the mode it has (`cp -p` keeps 0640).

### D5. Logging: what reaches the journal, tested

Each test: restart Xray with the variant, send three good requests through the client, one plain TLS request to port 443 (not a REALITY client), and one request to a blocked destination (`127.0.0.1:22`). Then read `journalctl -u xray`.

| `log` object in the config | Lines in the journal for the test traffic |
| --- | --- |
| none at all (this is what Jerry V1 writes) | Only `[Warning] … proxy/freedom: target blocked by a finalrule: tcp:127.0.0.1:22, blackholing connection for 1m19s`. No access lines, no client address. |
| `{"access":"none","loglevel":"warning"}` | The same single warning line. No client address. |
| `{"loglevel":"warning","maskAddress":"half"}` (no `access` key) | Access lines appear: `from 203.0.*.*:42673 accepted tcp:203.0.*.*:18080`, one per connection, plus the warning. |
| `{"loglevel":"debug"}` (no `access` key) | Access lines with full addresses: `from 203.0.113.20:58693 accepted tcp:203.0.113.10:18080`. |
| `{"access":"none","loglevel":"info"}` | No access lines, but per connection: `received request for tcp:<dest>`, `sniffed domain: <name>`, `dialing TCP to tcp:<dest>`, `connection opened to tcp:<dest>, local endpoint …`. Client addresses of non-REALITY connections appear: `REALITY: processed invalid connection from 203.0.113.10:54332: authentication failed or validation criteria not met`. |

What this means:

- With no `log` object, Xray v26.11.9 uses `DefaultLogConfig()`: access log off, error log to stdout at `warning`. Verified in `infra/conf/log.go` and `infra/conf/xray.go` at tag v26.11.9, and lab-tested.
- As soon as a `log` object exists and has no `access` key, the access log goes to stdout, so to the journal, with the client address and the destination of every connection. So: either write no `log` object, or always write `"access": "none"` in it.
- At `warning` with the access log off, the journal holds no client address. It does hold the destination of every blocked connection (the `finalrule` warning shows the destination IP and port, not the client).
- The key is `logLevel` in the source. Go's JSON decoder ignores case, and `loglevel` worked in every test above.
- Xray's own lines carry their own timestamp, so the journal shows two timestamps per line.
- Log location: stdout, so the journal (`journalctl -u xray`). `/var/log/xray/` stays empty unless the config names a file there.

### D6. Service behaviour, tested (stock unit)

| Test | Result |
| --- | --- |
| `kill -9` of the main process | `Main process exited, code=killed, status=9/KILL` → `Scheduled restart job, restart counter is at 1` 0.2 s later → `Started` 0.13 s later → `[Warning] core: Xray 26.11.9 started` 1.5 s later. Total 1.8 s under emulation, of which systemd's share (the 100 ms `RestartSec` plus overhead) is about 0.3 s. `NRestarts=1`. |
| `kill -TERM` of the main process | Xray exits with code 0. `Restart=on-failure` does not restart it: `ActiveState=inactive`, `Result=success`. The service stays down. |
| Start with a broken config (truncated JSON) | `systemctl restart xray` returns **0**. Three seconds later `systemctl is-active xray` prints `failed` and returns 3. `ExecMainStatus=23`, `Result=exit-code`, `NRestarts=0`, still 0 after six more seconds. No restart loop. |
| Start with the config file missing | Also exit status 23, `failed`, no restart. |
| Start while another process holds port 443 | `systemctl start xray` returns 0. Xray logs `Failed to start: app/proxyman/inbound: failed to listen TCP on 443 > … bind: address already in use` and exits with status **255**. systemd restarts it again and again (`restart counter is at 1 … 6`). In the lab each attempt took 1.9 s (emulated start-up), so five starts did not fit into the 10 s window and the loop went on until the port was free, when Xray came up by itself. On real hardware Xray starts in a fraction of a second, so the default limit (`StartLimitBurst=5` in `StartLimitIntervalSec=10s`, both confirmed with `systemctl show`) would be reached and the unit would stay `failed`. See D7 for the tested fix. |
| `systemctl stop xray` | 1.7 s (emulated). Clean: `Deactivated successfully`. |
| `systemctl restart xray` under a probe loop | The restart command took 1.4 s. Probes failed for about 5 s (emulated): the stop, the start-up, and then one more failed request (next row). |
| First new connection after any restart | Fails once. The server logs at info level `proxy/vless/inbound: ML-KEM-768 handshake failed > proxy/vless/encryption: expired ticket`. The client used the `0rtt` VLESS Encryption string and still held a ticket from before the restart. The next connection does a full handshake and works. Seen after every restart in the lab, `kill -9` included. |
| A download that is running during a restart | Cut: curl ended with exit 18, `transfer closed with 300392192 bytes remaining to read`. There is no reload: every config change is a restart and drops all live connections. |

Consequences for a tool:

- Never trust the exit code of `systemctl restart xray` or `systemctl start xray`. The unit is `Type=simple`, so both return 0 as soon as the process is forked. Wait two or three seconds, then check `systemctl is-active xray` (exit 0 and `active`) and that port 443 listens.
- Exit status 23 = configuration error, not restarted, by design. Exit status 255 = runtime start failure (for example the port is taken), restarted.

### D7. Sandbox drop-in, tested directive by directive

Method: each variant was installed as one drop-in on top of the vendor unit, then `daemon-reload`, `restart`, and a traffic test: three HTTP requests through the client (VLESS + REALITY + Vision + VLESS Encryption), one UDP echo through the proxy, one plain TLS request to port 443 (must fall through to the target), and a scan of the journal at `info` level. The REALITY `target` was a DNS name resolved through the `127.0.0.53` stub. The first of the three requests fails after every restart (see D6, expired ticket), so `000 200 200` is a pass.

| Variant | Service | Proxy TCP | UDP | Fall-through | `systemd-analyze security` |
| --- | --- | --- | --- | --- | --- |
| Stock vendor unit | active | pass | pass | pass | **6.9 MEDIUM** |
| A: round 1's `30-hardening.conf` as written | active | pass | pass | pass | 1.9 OK |
| B: A + round 1's `40-caps.conf` (`CAP_NET_BIND_SERVICE` only) | active | pass | pass | pass | 1.7 OK |
| C: B + `ProcSubset=pid` | active | pass | pass | pass | 1.7 OK, but the listen backlog fell from 4096 to **128** (`ss -ltn`), because Go can no longer read `/proc/sys/net/core/somaxconn` |
| D: B + `PrivateUsers=yes` | restart loop | fail | fail | fail | `listen tcp 0.0.0.0:443: bind: permission denied`, exit status 255 |
| E1: B + `RestrictAddressFamilies=AF_INET AF_INET6` only | active | pass | pass | pass | 1.6 OK |
| E2: B + `SystemCallFilter=~@privileged @resources` | active | pass | pass | pass | 1.5 OK |
| E3: B + `SocketBindAllow=tcp:443`, `SocketBindDeny=any` | active | pass | pass | pass | 1.7 OK |
| E4: B + `IPAddressDeny=10.0.0.0/8 172.16.0.0/12 192.168.0.0/16 169.254.0.0/16` | active | pass | pass | pass | 1.7 OK |
| E4b: E4 + `127.0.0.0/8` in the deny list | active | **fail** | fail | fail | `REALITY: failed to dial dest: dial tcp: lookup decoy.lab.test on 127.0.0.53:53: write udp …: write: operation not permitted` |
| E5: B + `NoExecPaths=/`, `ExecPaths=/usr/local/bin/xray` | active | pass | pass | pass | 1.7 OK |
| E6: B + `DevicePolicy=closed`, `PrivateIPC=yes`, E1, E2 | active | pass | pass | pass | 1.4 OK |
| F: A with an empty capability set | restart loop | fail | fail | fail | `bind: permission denied`, status 255 |
| **FINAL** (below) | active | pass | pass | pass | **1.4 OK** |
| FINAL without `SystemCallErrorNumber=EPERM` (a filtered call kills the process) | active, 0 restarts | pass | pass | pass | 1.4 OK |

`IPAddressDeny=` test in detail: the lab config holds an explicit `allow` rule for `169.254.169.254` and `10.0.2.15`, to imitate a mistake in Xray's own rules. Without the directive, requests through the proxy to both addresses returned 200. With it, both failed, while normal traffic kept working. So the directive is a working second wall behind Xray's built-in block of private ranges. It does not "block the proxying itself", as round 1 said.

`SocketBindDeny=any` on 24.04 (systemd 255) did not block ephemeral ports: the man page says `any` matches "any port with a positive value", and UDP through the proxy (which binds port 0) kept working. On 26.04 (systemd 259) the same two lines did block it (D17). So the final file adds `SocketBindAllow=udp`.

The final drop-in. Tested as one file with Xray v26.11.9: on Ubuntu 24.04 first without the line `SocketBindAllow=udp`, then on Ubuntu 26.04 with it (see D17 and the last lines of this section):

```ini
# /etc/systemd/system/xray.service.d/30-hardening.conf
[Service]
# File system: everything read-only, no /home or /root, private /tmp and /dev
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
PrivateDevices=yes
DevicePolicy=closed
ReadWritePaths=-/var/log/xray
NoExecPaths=/
ExecPaths=/usr/local/bin/xray
# Kernel interfaces
ProtectKernelTunables=yes
ProtectKernelModules=yes
ProtectKernelLogs=yes
ProtectControlGroups=yes
ProtectClock=yes
ProtectHostname=yes
ProtectProc=invisible
# Process
RestrictNamespaces=yes
RestrictRealtime=yes
RestrictSUIDSGID=yes
LockPersonality=yes
MemoryDenyWriteExecute=yes
RemoveIPC=yes
PrivateIPC=yes
# Network: IP sockets only, the only TCP port it may bind is 443,
# no traffic to or from private and link-local IPv4 ranges
RestrictAddressFamilies=
RestrictAddressFamilies=AF_INET AF_INET6
SocketBindAllow=tcp:443
SocketBindAllow=udp
SocketBindDeny=any
IPAddressDeny=10.0.0.0/8 172.16.0.0/12 192.168.0.0/16 169.254.0.0/16
# System calls
SystemCallArchitectures=native
SystemCallFilter=@system-service
SystemCallFilter=~@privileged @resources
SystemCallErrorNumber=EPERM
# Capabilities: only "bind a port below 1024"
CapabilityBoundingSet=
CapabilityBoundingSet=CAP_NET_BIND_SERVICE
AmbientCapabilities=
AmbientCapabilities=CAP_NET_BIND_SERVICE
```

Results with FINAL: 6 of 6 requests 200, UDP echo twice, fall-through 200, a 57 MB download, `169.254.169.254` and `10.0.2.15` through the proxy blocked, `CapEff: 0000000000000400`, `NoNewPrivs: 1`, `Seccomp: 2`, listener `LISTEN 0 4096 *:443 … bbr`, 0 restarts, `systemd-analyze verify` silent, no `denied` or `not permitted` line in the journal at `info` level.

The exact file above (with `SocketBindAllow=udp`) was then run on 24.04 as well, after a fresh `install --local`: same results, 1.4 OK. One difference on that run: the listener showed `cubic`, because the guest had been rebooted and `tcp_bbr` was no longer loaded (D8).

Reboot test (24.04): with the unit enabled and the drop-ins `20-restart.conf` and `30-hardening.conf` in place, `systemctl reboot`. After the boot: `enabled`, `active`, 0 restarts, `LISTEN 0 4096 *:443`, `CapEff: 0000000000000400`, `Seccomp: 2`, exposure 1.4 OK. `tcp_bbr` was not loaded and the listener used `cubic`, with the info line `failed to set TCP_CONGESTION no such file or directory` in the journal. So the sandbox survives a reboot, and the `bbr` pitfall of D8 is real after every reboot unless the module is loaded at boot.

Not in the final file, on purpose:

- `PrivateUsers=yes`: tested, binding 443 fails.
- `ProcSubset=pid`: tested, works but cuts the listen backlog to 128.
- `127.0.0.0/8` in `IPAddressDeny=`: tested, breaks the lookup of the REALITY target through the `127.0.0.53` stub, and then every client fails.
- `PrivateNetwork=yes`, `DynamicUser=yes`: not tested, same reasons as round 1.

Limits of this test:

- Not tested: Xray's own DNS over DoH and DoQ to an outside resolver (the lab has no internet), and IPv6 ranges in `IPAddressDeny=` (`fc00::/7`, `fe80::/10`). After applying the drop-in on a real server, test one request to a domain name through the proxy. If name lookups fail, first add back `AF_NETLINK` and `AF_UNIX` (variant B, also tested), then look at the journal at `info` level.
- If `/etc/resolv.conf` on the server points at a resolver in a private or link-local range (no `127.0.0.53` stub, as on some Debian images), `IPAddressDeny=` would block the lookup of the target. Check `grep nameserver /etc/resolv.conf` first. Needs a live test on Debian.
- `SocketBindAllow=tcp:443` must match the inbound port. A second inbound needs a second line.
- `SystemCallErrorNumber=EPERM` makes a filtered call fail quietly. Without it the process is killed (loud, and restarted). Both variants passed here, which means Xray v26.11.9 made no filtered call in this test.

Check that it is applied: `systemctl show xray -p ProtectSystem -p IPAddressDeny -p SystemCallFilter | head -c 300`, `grep -E 'CapEff|Seccomp' /proc/$(systemctl show -p MainPID --value xray)/status` (expect `CapEff: 0000000000000400`, `Seccomp: 2`), and `systemd-analyze security xray.service --no-pager | tail -1` (expect `1.4 OK`). Undo: delete the file, `systemctl daemon-reload`, `systemctl restart xray`.

### D8. Capabilities and `tcpcongestion: "bbr"`, tested

Guest state: default `cubic`, `tcp_bbr` not loaded, `net.ipv4.tcp_allowed_congestion_control = reno cubic`.

| Unit capabilities | `tcp_bbr` before start | Result (`ss -ltni 'sport = :443'`, live sockets with `ss -tin`) |
| --- | --- | --- |
| Stock (`CAP_NET_ADMIN` included), with or without `ProtectKernelModules=yes` | not loaded | The kernel loads `tcp_bbr` by itself when Xray sets the option. Listener and live sockets use `bbr`. The allowed list becomes `reno cubic bbr`. |
| `CAP_NET_BIND_SERVICE` only | not loaded | Sockets use `cubic`. Xray logs, at `info` level only: `failed to apply socket options to incoming connection > … failed to set TCP_CONGESTION no such file or directory`. The service runs normally. Nothing shows at `warning`. |
| `CAP_NET_BIND_SERVICE` only | loaded | Sockets use `bbr`. |

So: REALITY, Vision, VLESS Encryption, UDP and the fall-through all work with `CAP_NET_BIND_SERVICE` alone. `bbr` does not have to be the system default, but without `CAP_NET_ADMIN` the module must already be loaded, for example by `/etc/modules-load.d/bbr.conf` with the line `tcp_bbr`. Check: `ss -H -ltni 'sport = :443' | grep -c bbr` prints 1.

### D9. Restart policy drop-in, tested

Stock settings with a start that fails fast (minimal config, port 443 held by another process): five restarts in a few seconds, then `xray.service: Start request repeated too quickly.` and `ActiveState=failed`. The unit stayed failed after the port was free again. A manual `systemctl start xray` then worked.

With this drop-in:

```ini
# /etc/systemd/system/xray.service.d/20-restart.conf
[Unit]
StartLimitIntervalSec=0

[Service]
RestartSec=5s
```

- Same port conflict: `SubState=auto-restart`, one attempt every 5 s plus start-up time, no limit. When the port was freed, Xray was listening 3.1 s later with no action from outside.
- `kill -9`: listening again after about 8 s under emulation (5 s wait plus start-up and polling overhead).
- A broken config (exit 23) is still not restarted, because the vendor unit keeps `RestartPreventExitStatus=23`.
- Check: `systemctl show xray -p RestartUSec -p StartLimitIntervalUSec` prints `RestartUSec=5s` and `StartLimitIntervalUSec=0`.

Trade-off: with `RestartSec=5s` a crash costs 5 s more downtime than the stock 100 ms. A smaller value such as `1s` keeps most of the benefit. What matters is `StartLimitIntervalSec=0`.

### D10. Listening and binding, tested

- With the default `listen` (Jerry writes none), `ss -H -ltnp 'sport = :443'` shows one socket: `LISTEN 0 4096 *:443 *:* users:(("xray",pid=…,fd=3))`. `*:443` is a dual-stack IPv6 socket. Both an IPv4 client (`127.0.0.1:443`) and an IPv6 client (`[::1]:443`) were served. Xray's own log line says `listening tcp on 0.0.0.0:443`, which is misleading.
- With `net.ipv6.conf.all.disable_ipv6=1` set at runtime, the socket is still shown as `*:443`.
- Firewall consequence: port 443 is open on IPv6 as well as IPv4 unless the firewall or the `listen` key says otherwise.
- Port check before install: `ss -H -ltn 'sport = :443'` prints nothing when the port is free (tested on the fresh image). Add `-p` and run as root to see the owning process.
- Binding as a non-root user: works through `AmbientCapabilities=CAP_NET_BIND_SERVICE` (vendor unit and FINAL). With an empty capability set the bind fails (`bind: permission denied`, exit 255, restart loop). With an empty capability set and `sysctl net.ipv4.ip_unprivileged_port_start=443` it works too (tested, exposure score 1.5). That is an alternative, but it lets every local user bind ports from 443 up, so the capability is the better choice.

### D11. Memory footprint, tested (v26.11.9, FINAL drop-in, Jerry-shaped config)

| State | cgroup `MemoryCurrent` | Process RSS | of which anonymous | Threads / fds |
| --- | --- | --- | --- | --- |
| `{}` config, idle | 5.3 MB | 29.3 MB | 4.5 MB | 7 / 5 |
| Jerry-shaped config, idle 15 s after start | 10.5 MB | 38.6 MB | 9.5 MB | 8 / 6 |
| 16 parallel downloads through the proxy | 77 MB (peak 86 MB) | 40.9 MB | 11.7 MB | 12 / 38 |
| idle 20 s after that load | 13.1 MB | 41.1 MB | 11.9 MB | 12 / 6 |
| the same three steps with `Environment=GOMEMLIMIT=32MiB` | 10.2 / 73.9 / 12.9 MB (peak 82 MB) | 38.1 / 40.9 / 41.0 MB | 9.2 / 11.7 / 11.8 MB | |

- About 29 MB of the RSS is the binary itself, mapped from the page cache. The private memory of an idle server is about 10 MB.
- Under load the Go heap hardly grows (anonymous memory 9.5 → 11.7 MB). The cgroup number grows because the kernel charges TCP socket buffers to the unit (`sock` and `kernel` in `/sys/fs/cgroup/system.slice/xray.service/memory.stat`; a sample under load showed `anon 9207808`, `sock 6144000`).
- `GOMEMLIMIT=32MiB` reached the process (`/proc/<pid>/environ`) and changed nothing measurable, because the Go heap stays far below it. It is harmless and not needed at this scale.
- `MemoryHigh=` and `MemoryMax=` count socket buffers as well. Round 1's numbers (384M and 512M) are far above anything seen here. They were not tested under a heavy load. Not tested: many clients, long uptime.

### D12. Updates, tested

| Step | Command | Result | Time (emulated) |
| --- | --- | --- | --- |
| Test the new binary first | unzip the new zip to a temp dir, then `sudo XRAY_LOCATION_ASSET=<dir> runuser -u xray -- <dir>/xray run -test -config /usr/local/etc/xray/config.json` | `Configuration OK.`, exit 0. The service is not touched. | 2.9 s |
| Upgrade v26.10.31 → v26.11.9 | `install --version v26.11.9` | exit 0, service `active` on the new version | 44 s |
| Same version again | `install --version v26.11.9` | `info: The current version is same as the specified version. The version is v26.11.9.`, exit 0, nothing is touched (no permission reset, no unit rewrite) | 1.4 s |
| Geodata | `update-geodata` | exit 0, `geoip-full.dat: OK`, `geosite-expand.dat: OK`, no restart (same main PID) | 38 s |
| Rollback | `install --version v26.10.31` | exit 0, old version runs again | 33 s |
| Offline install | `install --local <zip> --without-geodata --logrotate 03:30:00` | exit 0 | 31 s |
| Check | `check` | First line `info: The current version of Xray is v26.11.9.` Then it needs `api.github.com`, which the lab proxy refuses: `error: Failed to get release list, please check your network.`, exit 1. The success path was read in the script, not run: two more `info:` lines (latest release, latest pre-release) and exit 0. | 3 s |

The upgrade in detail:

- Order of work: download, SHA-256 check and unzip come first. Only then does the script stop Xray, install the files, rewrite the units, reload systemd and start Xray. A failed download leaves the running service alone.
- Downtime: `Stopping` at 11:45:07.2, `Started` at 11:45:19.6, `Xray 26.11.9 started` at 11:45:21.6. That is 14.4 s under emulation. The probe loop failed for about 20 s, including the one failed first connection after the start (D6).
- Reset by the upgrade: `/usr/local/etc/xray` back to `0750 root:xray` (it had been set to 0755 on purpose), `config.json` back to `0640 root:xray` (from `0644 root:root`), a root-owned 0600 file in `/usr/local/share/xray/` changed to `0644 xray:xray`, `xray.service` rewritten (a local edit was lost), `10-donot_touch_single_conf.conf` rewritten, `geoip.dat` and `geosite.dat` replaced by the files bundled with the new release.
- Kept by the upgrade: the drop-ins `20-restart.conf` and `30-hardening.conf`, the content of `config.json`, and `config.json.bak` with its own mode `0600 root:root` (only `*.json` files are touched).
- After the upgrade the sandbox was still active and traffic passed.

Geodata in detail:

- `update-geodata` downloads `geoip-full.dat.gz` and `geosite-expand.dat.gz` plus `.sha256sum` files from `github.com/XTLS/Xray-rules-dat/releases/latest/download/` and installs them as `geoip.dat` (60.5 MB) and `geosite.dat` (111.7 MB), `0644 xray:xray`. The bundled files are 2.95 MB and 7.76 MB. So the action costs about 160 MB of disk.
- It always takes "latest". It cannot be pinned.
- Every later `install` puts the small bundled files back (seen in the rollback step), unless `--without-geodata` is given.
- Jerry's config uses only `geoip:ir`, and `ir` is in the bundled file. The README says to run `update-geodata` only "if you need GeoIP country categories other than `cn`, `ru`, and `ir`", and the Jerry-shaped config with `geoip:ir` loaded with the bundled file in every test here. So `update-geodata` is not needed for Jerry V1.

`--logrotate 03:30:00` in detail: it wrote `/etc/systemd/system/logrotate@.service`, `/etc/systemd/system/logrotate@.timer` and `/etc/logrotate.d/xray` (all `0644 root:root`), and enabled `logrotate@xray.timer` (next run `03:30:00` daily, `Persistent=true`). This is the only timer the installer can create. It rotates `/var/log/xray/*.log` (daily, 7 files, `copytruncate`). It updates nothing.

### D13. `remove` and `remove --purge`, tested

- `remove`: exit 0, 21 s. Deleted: `/usr/local/bin/xray`, `xray.service`, `xray@.service`, **both drop-in directories with every file in them, including the admin's own `20-restart.conf` and hardening file**, and `/usr/local/share/xray`. The enable symlink is removed. Left: `/usr/local/etc/xray/` with `config.json` (`0640 root:xray`), `/var/log/xray/`, the `xray` user and group, the `unzip` package, journal entries.
- A later `install` on that leftover state prints `WARNING: The 'xray' user already exists and will be reused to run Xray.`, keeps the existing `config.json`, and enables and starts the service with it.
- `remove --purge`: exit 0, 33 s. Also deletes `/usr/local/etc/xray` (with any backup files in it), `/var/log/xray`, `/etc/logrotate.d/xray`, `logrotate@.service` and `logrotate@.timer`. Left: the `xray` user and group (`getent passwd xray` still answers), the `unzip` package, journal entries. Clean up with `userdel xray` if wanted.
- Without `--purge`, `logrotate@.service` and `logrotate@.timer` stay on disk (read in the script: they are only in the delete list under `--purge`). The timer instance is stopped and disabled.

### D14. The manual alternative (no installer script)

What the script does can be reproduced in nine commands (read from the script; steps 3 to 7 were not run by hand here, but each is what the script ran in the tests above):

```sh
# 1. on the admin machine: download the zip and its .dgst once, check SHA-256, upload the zip
# 2. on the server, as root (unzip is not on Ubuntu cloud images):
apt-get install -y --no-install-recommends unzip
echo "<sha256>  /root/Xray-linux-64.zip" | sha256sum -c -
# 3. user
printf 'u xray - "Xray" /var/empty\n' | systemd-sysusers -
# 4. files
T=$(mktemp -d) && unzip -q /root/Xray-linux-64.zip -d "$T"
install -m 755 -o root -g root "$T/xray" /usr/local/bin/xray
install -d -m 755 -o xray -g xray /usr/local/share/xray
install -m 644 -o xray -g xray "$T/geoip.dat" "$T/geosite.dat" /usr/local/share/xray/
install -d -m 750 -o root -g xray /usr/local/etc/xray
# 5. config: upload to /usr/local/etc/xray/config.json, 0640 root:xray
# 6. unit: write /etc/systemd/system/xray.service (text in D2) and the drop-ins
# 7. systemctl daemon-reload && systemctl enable --now xray
rm -rf "$T"
```

Trade-off:

- Manual: no code from a third repository runs as root, the tool controls every byte, the SHA-256 pin is enforced by the tool, there is no `apt` call hidden inside, and `/var/log/xray`, `xray@.service` and the `10-donot_touch` drop-in can be left out. Cost: the tool must track changes that upstream makes to the unit and the permission model (the October 2026 change from `nobody` to `xray` is the example), and must write its own upgrade and removal steps.
- Script with `--local`: one command, upstream's layout, upstream's upgrade logic. It makes no GitHub call, but it does not verify the zip either. The tool must check the SHA-256 before calling it. The script file itself must be pinned by commit and hash.
- Script with `--version`: the script downloads and checks the zip against the `.dgst` from the same release. That protects against a damaged download, not against a replaced release.

### D15. Pinning and signatures

- Script: pin by commit in the URL and compare the SHA-256 (values in D1). `main` was still at commit `9d3ad49` on 2026-12-22 (`git ls-remote`).
- Release archive: pin `Xray-linux-64.zip` of v26.11.9 by SHA-256 `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82`. The older v26.10.31 zip used here: `e4bd9119f50ae7c41658b1abd0679ae06f98bd864a2907ff33f2f2cf7081b214`. For arm64 the asset is `Xray-linux-arm64-v8a.zip` (its hash was not fetched here).
- Signatures: Xray releases are not signed. The release workflow (`.github/workflows/release.yml` at tag v26.11.9) only writes a `.dgst` file with `openssl dgst` for md5, sha1, sha256 and sha512. It has no GPG, cosign or attestation step. The `.dgst` sits next to the zip in the same release, so it proves integrity of the transfer, not origin. A hash stored by the tool at review time is the only real pin.
- The installer's check is: `awk -F '= ' '/256=/ {print $2}'` on the `.dgst`, compared with `sha256sum` of the zip. With `--local` there is no check at all, only a test that the binary runs (`xray -version`).

### D16. Xray settings that count as server hygiene (documentation of December 2026, `XTLS/Xray-docs-next` commit `143d64f`, and source at v26.11.9)

Reported as found. Nothing here changes Jerry's design.

- Log (`docs/en/config/log.md`): `access`: "When this item is unspecified or empty, logs are output to stdout." "Special value `none`: disables the access log." `logLevel`: "debug" | "info" | "warning" | "error" | "none", "The default value is `"warning"`." `maskAddress`: "quarter" | "half" | "full", "automatically replaces IP addresses appearing in the log". `dnsLog`: bool. The page does not say that a missing `log` object turns the access log off. The source does (D5).
- Policy (`docs/en/config/policy.md`), level `"0"` defaults: `handshake` 60 s ("if the time used during the handshake phase exceeds this time, the connection is interrupted"), `connIdle` 300 s, `uplinkOnly` 1 s, `downlinkOnly` 1 s, `bufferSize` "On ARM64, MIPS64, MIPS64LE platforms, the default value is `4`. On other platforms, the default value is `512`" (kB per connection; ARM, MIPS: 0). The statistics switches (`statsUserUplink`, `statsUserDownlink`, `statsUserOnline`, and the four `system.stats…` keys) are off unless set to `true`.
- API (`docs/en/config/api.md`): "You can enable the interface through the `api` configuration module." and "Most users will not need this API". With no `api` object there is no API listener. Lab-tested: the Jerry-shaped config opens exactly one listening socket (6 file descriptors at idle).
- Stats (`docs/en/config/stats.md`): statistics exist only when the config has a `"stats": {}` object. Jerry writes none.
- Private addresses (`docs/en/config/outbounds/freedom.md`): "If no explicit rule matches, the built-in fallback rule is used: … traffic from `VLESS`, `VMess`, `Trojan`, `Shadowsocks`, `Hysteria`, or `WireGuard` inbounds blocks private and reserved IP ranges by default; other traffic is fully allowed by default." Lab-tested: a request through the proxy to `127.0.0.1:22` was refused with `[Warning] proxy/freedom: target blocked by a finalrule: tcp:127.0.0.1:22, blackholing connection for 1m19s` (the hold time is random, 34 s to 79 s in four tries). An explicit `allow` rule above it does open a private address (that is how the lab reached its test server), so no `allow` rule for private ranges may ever be written.
- BitTorrent (`docs/en/config/routing.md`, `inbound.md`): a routing rule with `"protocol": ["bittorrent"]` and a block outbound, with sniffing on. "`bittorrent` Only has the most basic sniffing; may not work for much encrypted and obfuscated traffic." Jerry's config has no `routing` object, so this would be an addition. Not tested here.

### D17. Ubuntu 26.04, tested

Guest: Ubuntu 26.04.1 cloud image of December 2026, kernel 7.0.0-48, systemd 259.9-0ubuntu0.1, `sudo-rs` 0.2.13, uutils coreutils 0.10.0 (`install`, `mktemp`, `sha256sum`, `chown`, `chmod` are the Rust versions).

- The pinned installer works unchanged over non-interactive SSH: `sudo bash install-release.sh install --version v26.11.9`, exit 0, 71 s emulated. It ran `apt -y --no-install-recommends install unzip` (unzip 6.0-29ubuntu1) from the lists shipped in the image. User `xray` got UID and GID 982. Paths, owners and modes are identical to D2. No timer.
- Stock unit: exposure 6.9 MEDIUM, listener `*:443`, TCP, UDP and fall-through pass.
- Round 1's hardening plus `CAP_NET_BIND_SERVICE` only: pass, 1.7 OK.
- `ProcSubset=pid`: pass, backlog 128 (same as 24.04). `PrivateUsers=yes`: bind fails (same as 24.04).
- `bbr`: same three results as in D8.
- `IPAddressDeny=`: same result as on 24.04.
- **Difference:** with `SocketBindAllow=tcp:443` and `SocketBindDeny=any`, UDP through the proxy fails on 26.04: `proxy/freedom: failed to open connection to udp:203.0.113.10:5353 > … listen udp 0.0.0.0:0: bind: operation not permitted`. On 24.04 (systemd 255, kernel 6.8) the same two lines let UDP pass. The man page text is the same in systemd 255 and 259 ("any port with a positive value"). TCP is not affected, because an outgoing TCP connection does not call `bind`. Adding `SocketBindAllow=udp` fixes it (tested on 26.04: UDP echo twice, 6 of 6 requests, fall-through, download, 1.4 OK). Leaving all three `SocketBind…` lines out also works (1.4 OK, the score does not count them).
- So the final file in D7 carries `SocketBindAllow=udp`. Without it, on 26.04, UDP relaying and Xray's DNS over QUIC (`quic+local://…`, which binds a UDP socket) would fail while TCP keeps working, which is easy to miss.

## Not done, and open points

- `check` against the real GitHub API (the lab proxy refuses `api.github.com`). Read in the script only.
- Xray's own DNS over DoH and DoQ, and proxying to domain names, under the sandbox (no internet in the lab). The path "REALITY target as a DNS name through the `127.0.0.53` stub" was tested.
- IPv6 ranges in `IPAddressDeny=`, and real IPv6 traffic beyond `[::1]`.
- A reboot with Xray installed was run on 24.04 only (D7), not on 26.04.
- An install on a host where the installer's `apt install unzip` fails (no network to the mirror, or stale lists). From the script: `error: Installation of unzip failed, please check your network.`, exit 1.
- The fresh-install path with a broken config already in place. From the script: `systemctl start` returns 0, then `warning: Failed to enable and start the Xray service`, and the script still exits 0. On the upgrade path the same case gives `error: Failed to start Xray service.` and exit 1. Not run.
- Debian 12 and 13: nothing tested (no Debian image in this sandbox). The script uses the same `apt` path there. `RestrictAddressFamilies`, `IPAddressDeny` and `SocketBind…` exist in systemd 252 and 257, but the `SocketBindDeny=any` difference between systemd 255 and 259 means it needs a live test on each.
- Memory under many clients or long uptime, and `MemoryHigh=`/`MemoryMax=` limits.
- The BitTorrent routing rule.
- arm64: nothing tested. The asset name `Xray-linux-arm64-v8a.zip` comes from the script.
- The manual install steps in D14 were not run by hand.

## For other topics

- Topic 6 (kernel, BBR): if the Xray unit is reduced to `CAP_NET_BIND_SERVICE`, the `tcp_bbr` module must be loaded at boot (`/etc/modules-load.d/`), even when the system default stays `cubic`. With the stock unit the kernel loads it on demand. Once loaded, `net.ipv4.tcp_allowed_congestion_control` lists `bbr` by itself. Lab-tested on kernels 6.8 and 7.0.
- Topic 2 (firewall) and topic 7 (IPv6): Xray listens on one dual-stack socket `*:443`. An IPv6 firewall rule set that forgets 443, or one that leaves it open by accident, both matter.
- Topic 9 (monitoring): useful signals found here: `systemctl is-active xray` (exit 23 leaves it `failed` for good, a clean exit leaves it `inactive`), `systemctl show xray -p NRestarts`, a listener on 443, and the reachability of the REALITY target from the server. If the server cannot resolve or reach the target, every client fails, valid ones too (seen with a blocked resolver: `REALITY: failed to dial dest`, info level only).
- Topic 20 (systemd): `SocketBindDeny=any` with `SocketBindAllow=tcp:443` let UDP binds to port 0 pass on systemd 255 (kernel 6.8) and blocked them on systemd 259 (kernel 7.0), with identical man page text. Also: `systemctl start` and `restart` return 0 for a `Type=simple` unit even when the process exits with 23 a second later.
- Topic 13 (privacy): the journal of a server with Jerry's config holds no client addresses at the default level. It does hold blocked destinations (`target blocked by a finalrule: tcp:<ip>:<port>`).
- Topics 22 and 23 (rehearsals): both cloud images ship apt package lists from the image build, and `unzip` is not installed. The installer's hidden `apt install unzip` worked without `apt-get update` on images one week old.
- Topic 3 (updates): Xray is outside apt. Nothing updates it. An upgrade is one command plus the checks in D12.
- (Jerry's config side, not Part A) A REALITY `target` whose TLS server does not negotiate ALPN made every REALITY handshake fail in the lab. The client saw `EOF`. The server logged only `REALITY: processed invalid connection from <addr>: handshake did not complete successfully` at info level, and with `"show": true` it printed `hs.handshake() err: payload[0]: 8, padding: -4`. Cause: the target's Encrypted Extensions record (28 bytes) was shorter than the one REALITY has to send. With `-alpn h2,http/1.1` on the lab target (37 bytes) it worked. Real HTTPS sites negotiate `h2`, so this is a lab trap, but it shows that the target's handshake shape matters.

## Sources

Read locally (clones and downloads made 2026-12-22, kept in the lab scratch folder):

- Installer: [install-release.sh at commit 9d3ad49](https://raw.githubusercontent.com/XTLS/Xray-install/9d3ad49a3294d4c1d042f1fb6a16360b4d1befd1/install-release.sh), [README at the same commit](https://raw.githubusercontent.com/XTLS/Xray-install/9d3ad49a3294d4c1d042f1fb6a16360b4d1befd1/README.md).
- Xray-core at tag v26.11.9: [main/run.go](https://raw.githubusercontent.com/XTLS/Xray-core/v26.11.9/main/run.go) (exit codes, signals), [main/confloader/external/external.go](https://raw.githubusercontent.com/XTLS/Xray-core/v26.11.9/main/confloader/external/external.go) (accepted file extensions), [infra/conf/log.go](https://raw.githubusercontent.com/XTLS/Xray-core/v26.11.9/infra/conf/log.go) (log defaults), [infra/conf/transport_security.go](https://raw.githubusercontent.com/XTLS/Xray-core/v26.11.9/infra/conf/transport_security.go) (REALITY keys), [transport/internet/sockopt_linux.go](https://raw.githubusercontent.com/XTLS/Xray-core/v26.11.9/transport/internet/sockopt_linux.go) and [system_listener.go](https://raw.githubusercontent.com/XTLS/Xray-core/v26.11.9/transport/internet/system_listener.go) (TCP_CONGESTION, info-level failure), [proxy/freedom/freedom.go](https://raw.githubusercontent.com/XTLS/Xray-core/v26.11.9/proxy/freedom/freedom.go) (final rules), [.github/workflows/release.yml](https://raw.githubusercontent.com/XTLS/Xray-core/v26.11.9/.github/workflows/release.yml) (`.dgst`, no signing).
- Release assets: [Xray-linux-64.zip v26.11.9](https://github.com/XTLS/Xray-core/releases/download/v26.11.9/Xray-linux-64.zip) and its [.dgst](https://github.com/XTLS/Xray-core/releases/download/v26.11.9/Xray-linux-64.zip.dgst); the same for v26.10.31.
- Xray manual, `XTLS/Xray-docs-next` at commit `143d64f` (2026-12-21): [log.md](https://raw.githubusercontent.com/XTLS/Xray-docs-next/main/docs/en/config/log.md), [policy.md](https://raw.githubusercontent.com/XTLS/Xray-docs-next/main/docs/en/config/policy.md), [api.md](https://raw.githubusercontent.com/XTLS/Xray-docs-next/main/docs/en/config/api.md), [stats.md](https://raw.githubusercontent.com/XTLS/Xray-docs-next/main/docs/en/config/stats.md), [routing.md](https://raw.githubusercontent.com/XTLS/Xray-docs-next/main/docs/en/config/routing.md), [outbounds/freedom.md](https://raw.githubusercontent.com/XTLS/Xray-docs-next/main/docs/en/config/outbounds/freedom.md).
- systemd man page sources: [systemd.resource-control v255](https://raw.githubusercontent.com/systemd/systemd/v255/man/systemd.resource-control.xml) and [v259](https://raw.githubusercontent.com/systemd/systemd/v259/man/systemd.resource-control.xml) (`SocketBindAllow=`, `IPAddressDeny=`), [systemd.exec v255](https://raw.githubusercontent.com/systemd/systemd/v255/man/systemd.exec.xml).
- Image contents: `/home/user/lab/images/noble-server-cloudimg-amd64.manifest` and `resolute-server-cloudimg-amd64.manifest` (`curl`, `gzip`, `logrotate` present, `unzip` absent).
- Jerry's config shape: `/home/user/jerry/docs/config-reference.md` ("The complete configuration") and `/home/user/jerry/starter_config/config_cooker.py`.
- Round 1: `/home/user/jerry/notes/part-a/05-network-xray-runtime.md` (items 5.10 to 5.22) and `/home/user/jerry/notes/part-a/00-checklist.md` (phase 8).

Lab scripts and raw configs (not part of the repository): `/home/user/lab/08/stage/` (`t-test.sh`, `t-service.sh`, `t-sb.sh`, `t-smoke.sh`, `t-bbr.sh`, `t-misc.sh`, `t-mem.sh`, `t-upd.sh`, the drop-in variants in `sb/`, the config variants in `cfg/`).
