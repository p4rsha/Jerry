# Area 6: Monitoring, alerts, self-healing and backups

Researched 2026-12-18 for a small Debian 12/13 or Ubuntu 24.04/26.04 VPS that runs Xray (VLESS + REALITY on TCP 443) and is managed by Jerry over `ssh <alias> "<command>"`.

## Summary

A box you "set up once and forget" still needs four things: a way to tell a human (one notification channel behind one small `notify` script), a watcher that lives *off* the box (an external TCP/ping monitor plus a dead-man heartbeat, because a dead box cannot report its own death), local self-healing (systemd restart policy plus a failure hook), and a cheap way to rebuild (Jerry plus an encrypted copy of the few secrets the box holds). Almost everything else in this area is one systemd timer that runs a shell script every 5 minutes (fast checks) and one that runs daily (slow checks), each alerting only on a *change* of state, plus a weekly digest that also proves the alert path still works. Heavy stacks (Netdata, Prometheus, Monit) and host intrusion tools (AIDE, rkhunter, chkrootkit, auditd) are mostly noise on one small proxy box; cheaper, higher-signal replacements are given. Two findings worth knowing early: (1) on both Debian and Ubuntu, `apt.systemd.daily` ignores the exit code of `unattended-upgrade`, so `apt-daily-upgrade.service` never "fails" and an `OnFailure=` hook on it will not catch failed upgrades; check the age of `/var/lib/apt/periodic/upgrade-stamp` instead. (2) Since systemd 240, `OnFailure=` only fires after automatic restarts give up, so a crash loop that recovers is silent unless you also watch the `NRestarts` counter. For a proxy box, the most likely "outage" is the IP being blocked in the client's country; only a check from inside that country (in practice: the admin's own client or laptop) can see that, so it is a human/external item.

How facts were checked: web pages linked per item; Ubuntu 24.04 package contents (unit files, configs, man pages, scripts) were downloaded from the Ubuntu archive with `apt-get download` and read locally. Facts marked "own knowledge" were not re-checked.

## Items (short list)

1. Notification channel + `/usr/local/sbin/notify` wrapper (must)
2. External uptime monitor: ICMP + TCP 443 from off-box (must)
3. Dead-man heartbeat to healthchecks.io from a timer (must)
4. Xray restart policy and start limits (drop-in) (must)
5. `OnFailure=` alert template unit (recommended)
6. Use systemd timers, not cron, for all checks (must, decision)
7. Health-check framework: one 5-minute script, state files, dedupe, "resolved" messages (must)
8. Disk space and inode check (must)
9. Memory, swap and OOM-kill check (recommended)
10. Failed systemd units check + Xray auto-recovery and restart counter (must)
11. Pending reboot check (recommended)
12. Unattended-upgrades health check (must)
13. SSH and console login alerts (recommended)
14. Drift check: new users, keys, sudoers, listening ports, units, cron (recommended)
15. Certificate and key expiry (optional; not needed for plain REALITY)
16. REALITY target health check (recommended)
17. Bandwidth tracking and cap alert with vnStat (recommended)
18. Weekly digest (custom) instead of logwatch/logcheck (recommended; logwatch/logcheck optional)
19. Heavy monitoring stacks: Netdata, Prometheus node_exporter, Monit (optional, verdict: skip)
20. Intrusion and integrity tools: auditd, AIDE, rkhunter, chkrootkit, Lynis, `dpkg --verify` (optional, verdict mostly skip)
21. OS-level self-healing: reboot on kernel panic, watchdog (optional)
22. Provider snapshots and automatic backups (recommended)
23. Off-box config backup pulled by Jerry (must)
24. Rebuild-from-Jerry as the main recovery path, plus a yearly drill (must)
25. Detecting that the IP is blocked from the client's country (must, human + external)
26. Billing, account and provider-mail awareness (must, human)
27. Monthly and quarterly human review (must, human)

Conventions used below (names are suggestions for Jerry, not standards): scripts in `/usr/local/sbin/`, settings and secrets in `/etc/jerry/` (mode 0700, files 0600, root-owned), state in `/var/lib/jerry-health/`, units named `jerry-*.service` / `jerry-*.timer` in `/etc/systemd/system/`.

Version facts used across items (verified unless marked):

| | Debian 12 bookworm | Debian 13 trixie | Ubuntu 24.04 noble | Ubuntu 26.04 resolute |
|---|---|---|---|---|
| systemd | 252 (own knowledge) | 257 (own knowledge) | 255 (verified locally, `systemd 255.4-1ubuntu8.x`) | newer than 255 (not checked) |
| OpenSSH | 9.2 (own knowledge) | 10.0 (own knowledge) | 9.6p1 (verified, package `1:9.6p1-3ubuntu13.20`) | 10.x (not checked) |
| rsyslog / `/var/log/auth.log` by default | no, journald only (verified, [Debian 12 release notes 5.1.7](https://www.debian.org/releases/bookworm/i386/release-notes/ch-information.en.html)) | no (own knowledge) | yes (own knowledge) | not checked |
| needrestart by default | no | no | yes on server (own knowledge; README.Ubuntu in package confirms behaviour) | not checked |
| update-notifier-common (`/usr/lib/update-notifier/apt-check`) | not available (own knowledge) | not available | yes | yes (assumed) |
| Other | | | | released 23 April 2026, supported to April 2031; `sudo` is sudo-rs; parts of coreutils are the Rust uutils; chrony is the default time daemon ([release notes](https://documentation.ubuntu.com/release-notes/26.04/), [OMG Ubuntu](https://www.omgubuntu.co.uk/2026/04/ubuntu-26-04-lts-changes-since-24-04)) |

Consequences for scripts: read logs with `journalctl`, not `/var/log/auth.log`; match both `sshd` and `sshd-session` log identifiers (OpenSSH 9.8+ logs per-connection messages with `SYSLOG_IDENTIFIER=sshd-session`, verified in [Red Hat bug 2315252](https://bugzilla.redhat.com/show_bug.cgi?id=2315252); Debian's trixie fail2ban carries `update-ssh-9.8` and `update-ssh-10.0` patches for the same reason); `RestartSteps=` needs systemd 254+ (not Debian 12); test any text parsing of `df`, `ls`, `date` on 26.04 because some coreutils are the Rust versions there.

---

## 1. Notification channel and the `notify` wrapper

**What and why.** Every check below must reach one human on his phone. Put all delivery logic in one script so checks only call `notify <priority> <title> <body>` and Jerry can swap channels without touching checks.

**Comparison (for one admin):**

| Channel | Cost / limits | Setup on box | Pros | Cons |
|---|---|---|---|---|
| ntfy.sh public server | Free, no account. Anonymous use is rate limited (default config: burst 60 requests, then 1 per 5 s; ntfy.sh free tier is about 250 messages/day per the third-party summary below). Messages >4,096 bytes become attachments. Cache 12 h. | `curl` only | Simplest; priorities 1-5; Android/iOS/web app | Topics are public: the topic name is the password. Use a long random topic. Paid plans (from ~$5-6/month) give reserved topics and tokens. |
| ntfy self-hosted (elsewhere) | Free (open source) | `curl` + token | Full control, ACLs (`auth-default-access: deny-all`), tokens | Needs another always-on machine. Never host it on the box it watches. |
| Telegram bot | Free. Telegram asks bots to send no more than ~1 message per second to one chat. | `curl` + bot token + chat id | Most people already have the app | Telegram itself may be blocked in the admin's country, so alerts may only arrive when the proxy works, which is exactly when you don't need them. |
| Email via msmtp + SMTP relay | Free to cheap (your mailbox with an app password, or a transactional relay) | `msmtp`, `msmtp-mta` (provides `/usr/sbin/sendmail`), `/etc/msmtprc` | Also serves `unattended-upgrades` mail, cron `MAILTO`, logcheck, AIDE | More moving parts; many VPS providers block outbound port 25 (use 587/465); mail can land in spam. |
| Webhook (Discord, Slack, Matrix, Gotify, own endpoint) | Usually free | `curl -H 'Content-Type: application/json' -d '{"content":"..."}' <url>` | Fits if the admin already lives in that app | Same blocking question as Telegram; formats differ. |
| healthchecks.io as the router | Free plan: 20 checks | `curl` to `hc-ping.com` | One service does heartbeats and alerts; it forwards to email, Telegram, ntfy, webhooks and more (integration list from own knowledge) | Only "up/down" semantics, not free-text alerts. |

**Recommendation.** Primary: ntfy (public server with a 30+ character random topic, or self-hosted elsewhere) or Telegram, whichever the admin can receive *without the proxy*. Fallback: email via msmtp (also needed if you want unattended-upgrades or AIDE mail). Off-box watchers (items 2 and 3) send through their own channels, so they keep working when the box is dead.

**How.**

`/etc/jerry/notify.env` (Jerry generates it; `chmod 600`):

```sh
NTFY_URL="https://ntfy.sh/RANDOM_32_CHARS"      # or https://ntfy.example.org/TOPIC
NTFY_TOKEN=""                                   # tk_... if self-hosted with ACLs or paid plan
TG_TOKEN=""                                     # 123456:ABC... from @BotFather
TG_CHAT=""                                      # numeric chat id (from getUpdates after you message the bot)
MAIL_TO=""                                      # admin@example.org, needs msmtp-mta
```

`/usr/local/sbin/notify` (mode 0700):

```bash
#!/bin/bash
# notify <priority 1-5> <title> [body]   (body from stdin if omitted)
set -u
. /etc/jerry/notify.env
prio="${1:-3}"; title="[$(hostname -s)] ${2:-alert}"
body="${3-$(cat)}"; body="${body:0:3500}"        # stay under ntfy 4096 B and Telegram 4096 chars
sent=1
if [ -n "${NTFY_URL:-}" ]; then
  auth=(); [ -n "${NTFY_TOKEN:-}" ] && auth=(-H "Authorization: Bearer $NTFY_TOKEN")
  curl -fsS --max-time 10 --retry 2 "${auth[@]}" -H "Title: $title" -H "Priority: $prio" \
       --data-binary "$body" "$NTFY_URL" >/dev/null && sent=0
fi
if [ $sent -ne 0 ] && [ -n "${TG_TOKEN:-}" ]; then
  curl -fsS --max-time 10 --retry 2 --data-urlencode "chat_id=$TG_CHAT" \
       --data-urlencode "text=$title"$'\n'"$body" \
       "https://api.telegram.org/bot$TG_TOKEN/sendMessage" >/dev/null && sent=0
fi
if [ $sent -ne 0 ] && [ -n "${MAIL_TO:-}" ] && [ -x /usr/sbin/sendmail ]; then
  printf 'To: %s\nSubject: %s\n\n%s\n' "$MAIL_TO" "$title" "$body" | /usr/sbin/sendmail -t && sent=0
fi
logger -t notify "prio=$prio sent=$([ $sent -eq 0 ] && echo yes || echo NO) title=$title"
exit $sent
```

Email path (only if used): `apt install msmtp msmtp-mta bsd-mailx` and `/etc/msmtprc` (mode 0600):

```
defaults
auth on
tls on
tls_trust_file /etc/ssl/certs/ca-certificates.crt
logfile /var/log/msmtp.log
account relay
host smtp.example.org
port 587
from vps1@example.org
user vps1@example.org
password <app-password>
account default : relay
aliases /etc/aliases
```

with `/etc/aliases` containing `root: admin@example.org` and `default: admin@example.org`. Test: `echo test | mail -s test root`.

Setup test: `notify 3 "setup test" "hello"` must arrive on the phone before anything else is configured.

**Kind:** one-time. **Automation:** built-in after setup (script; Jerry writes the env file). **Priority:** must; every other alert depends on it.

**Debian vs Ubuntu.** Same. On Debian the `msmtp` package may ask (debconf) whether to enable its AppArmor profile; with AppArmor on, keep the config in `/etc/msmtprc` and the log in a path the profile allows (own knowledge, check `/etc/apparmor.d/usr.bin.msmtp`).

**Pitfalls.** Choose a channel the admin can receive from his country without the proxy. Tokens in `curl` arguments are visible in `ps` to other local users (fine on a one-admin box; otherwise use `curl --config -` with stdin). Don't put the ntfy topic or bot token in a public git repo. Never `set -e` in a script that alerts: a failed send must not stop the remaining checks. Telegram `text` over 4,096 characters is rejected (own knowledge).

**Sources.** [ntfy FAQ](https://docs.ntfy.sh/faq/) (topic name is the password, 12 h cache, rate limits); [ntfy publish docs](https://docs.ntfy.sh/publish/) (Title/Priority headers, 4,096-byte limit); [ntfy config docs](https://docs.ntfy.sh/config/) (default rate limits, `auth-default-access`, tokens); [ntfy.sh plan summary, third party](https://woopy.dev/blog/ntfy-vs-pushover/) (250 msgs/day free, paid tiers); [ntfy terms](https://docs.ntfy.sh/terms/); [Telegram Bot FAQ](https://core.telegram.org/bots/faq) (1 msg/s per chat); healthchecks.io [pricing](https://healthchecks.io/pricing).

---

## 2. External uptime monitor (off-box)

**What and why.** Something outside the box must notice when the box, its network, or Xray stops answering. A script on the box cannot report that it is dead, that the provider's network is down, or that the box is frozen.

**How.** Create, on an external service, at least:

- **TCP port monitor** on `<IPv4>:443` (Xray is listening). Add `[<IPv6>]:443` if clients use IPv6.
- **Ping (ICMP) monitor** on the IPv4 (box/network alive). Skip it if your firewall drops ICMP; then the TCP check alone is fine.
- Optional: **TCP port monitor** on the SSH port, if it is reachable from the internet.

Do not use an HTTP/keyword monitor on 443: REALITY forwards non-client connections to the target site, so an HTTP check measures the target, not your box.

Options, free tiers checked 2026-12-18:

- **UptimeRobot Free:** 50 monitors, 5-minute interval, HTTP, keyword, ping and port monitors; alerts by email and mobile app push plus a few integrations (Google Chat, Discord, Pushover, Pushbullet, Splunk On-Call). Telegram and Slack start on the paid Solo plan; webhooks on Team; heartbeat (cron) monitors are paid. The vendor's FAQ says all plans allow commercial use; one 2026 blog post claims a non-commercial clause from Dec 2024, which the vendor disputes. Low risk for a personal box.
- **Uptime Kuma** (self-hosted, open source; 2.0 released in October 2025) on a *different* machine: a home Raspberry Pi, a NAS, or a second cheap VPS at a different provider. It supports TCP port, ping and "push" (heartbeat) monitors and many notification types (ntfy, Telegram, email...). A home instance inside the client's country also covers item 25.
- **healthchecks.io** does not probe; it waits for pings (item 3).

**Kind:** one-time setup, ongoing built-in. **Automation:** built-in (external service). **Priority:** must; it is the only thing that sees a dead box.

**Debian vs Ubuntu.** None.

**Pitfalls.** A probe from the US/EU says "up" even if the IP is blocked in the client's country (item 25). If the firewall rate-limits or geo-blocks, allow the monitor (UptimeRobot publishes its IP list, own knowledge). Five-minute checks mean up to ~5-10 minutes before you hear. Don't host the monitor on the box it watches. Keep the UptimeRobot account email one you read.

**Sources.** [UptimeRobot free plan page](https://uptimerobot.com/free-uptime-monitoring/); [UptimeRobot pricing](https://uptimerobot.com/pricing.md); [blog post claiming non-commercial clause (disputed)](https://dev.to/r0tten0x/uptimerobot-free-plan-in-2026-the-limits-thatll-actually-bite-you-445g); [Uptime Kuma 2.0 release coverage, 20 Oct 2025](https://linuxiac.com/uptime-kuma-2-0-arrives-with-mariadb-support-modern-ui-refresh/).

---

## 3. Dead-man heartbeat (healthchecks.io pinged by a timer)

**What and why.** The box pings a URL every few minutes; if pings stop, the service alerts you. This catches what the TCP monitor misses: the box is up but its timers, outbound network, DNS, or the health script itself are broken. It is also how you know the alert system on the box is alive.

**How.**

1. On healthchecks.io (free "Hobbyist": 20 checks, 100 log entries per check) create:
   - check `vps1-health`: period 5 min, grace 10 min (pinged by the 5-minute health timer, item 7);
   - check `vps1-daily`: period 1 day, grace 2 h (pinged by the daily timer);
   - optional `vps1-backup`: period 7 days, grace 1 day (pinged by Jerry from the laptop after a successful pull backup, item 23).
2. Add integrations on healthchecks.io: email plus ntfy or Telegram (independent of the box).
3. Put the ping URLs in `/etc/jerry/health.env`: `HC_URL=https://hc-ping.com/<uuid>` and `HC_DAILY_URL=...`.
4. Last line of each check script:

```bash
curl -fsS -m 10 --retry 3 -o /dev/null --data-raw "problems=$problems" "$HC_URL" || true
```

(Ping endpoints accept GET or POST and optional `/start` and `/fail` suffixes; own knowledge, see healthchecks docs.)

Meaning of the heartbeat: "the box is alive and the script ran", not "everything is fine". Problems are reported by `notify`; don't also send `/fail` for them or you get every alert twice.

**Kind:** one-time setup, ongoing built-in. **Automation:** built-in (external service + timer). **Priority:** must.

**Debian vs Ubuntu.** None.

**Pitfalls.** The UUID works like a password (anyone with it can ping and hide an outage); Jerry stores it as a secret. UptimeRobot heartbeat monitors are paid, so use healthchecks.io or Uptime Kuma "push" monitors. Do not use multiple free accounts to dodge limits (healthchecks.io calls that abuse). healthchecks.io is open source and can be self-hosted elsewhere if the free tier ever changes.

**Sources.** [healthchecks.io pricing](https://healthchecks.io/pricing) (20 checks, 100 log entries, multi-account rule); [healthchecks.io FAQ](https://healthchecks.io/faq).

---

## 4. Xray restart policy and start limits

**What and why.** If Xray crashes, systemd should restart it within seconds. If it keeps crashing, systemd should stop trying (so a broken config does not spin forever) and an alert should fire.

**How.** First look at what the installer ships: `systemctl cat xray`. The official XTLS installer puts the unit at `/etc/systemd/system/xray.service` (and `xray@.service`), the binary at `/usr/local/bin/xray`, configs at `/usr/local/etc/xray/*.json`, and since a recent release runs the service as a dedicated `xray` user instead of `nobody`. From own knowledge (not re-checked) the shipped unit has `Restart=on-failure` and `RestartPreventExitStatus=23` (exit 23 = config error, so a bad config does not restart-loop).

Add your own drop-in, which survives installer updates that rewrite `xray.service`:

`/etc/systemd/system/xray.service.d/50-jerry-restart.conf`

```ini
[Unit]
# at most 5 starts in 10 minutes, then the unit stays "failed" and OnFailure= fires
StartLimitIntervalSec=10min
StartLimitBurst=5
OnFailure=jerry-unit-failed@%n.service

[Service]
Restart=always
RestartSec=5s
# Optional, systemd >= 254 only (Ubuntu 24.04+, Debian 13; NOT Debian 12):
# RestartSteps=4
# RestartMaxDelaySec=1min
```

Then `systemctl daemon-reload && systemctl restart xray`. Verify: `systemctl show xray -p Restart -p RestartUSec -p StartLimitBurst -p StartLimitIntervalUSec -p OnFailure -p NRestarts`. Test: `systemctl kill -s SIGKILL xray; sleep 7; systemctl is-active xray` should print `active` and `NRestarts` should go up by one.

Check other long-running units the same way: `systemctl show -p Restart ssh chrony systemd-timesyncd vnstat fail2ban 2>/dev/null`. vnStat already ships `Restart=on-failure` (verified in the 2.12 unit); Debian/Ubuntu `ssh.service` ships `Restart=on-failure` (own knowledge).

**Kind:** one-time. **Automation:** built-in (systemd). **Priority:** must; cheapest self-healing there is.

**Debian vs Ubuntu.** `RestartSteps=`/`RestartMaxDelaySec=` were added in systemd 254: present on Ubuntu 24.04 (255) and Debian 13, missing on Debian 12 (252). Older systemd ignores unknown keys with a warning in the journal, so the commented lines are safe to leave.

**Pitfalls.** `StartLimit*` belong in `[Unit]`, not `[Service]`. `Restart=always` with `StartLimitIntervalSec=0` restarts forever and `OnFailure=` never fires: a crash loop becomes invisible. Restart applies after a `kill`, but not after `systemctl stop`. `RestartPreventExitStatus=23` from the vendor unit still applies with `Restart=always`. Once the start limit is hit, the unit stays failed until `systemctl reset-failed xray` (item 10 automates a slow retry). Name the drop-in so it sorts after the installer's own drop-in (the installer has used `10-donot_touch_single_conf.conf`, own knowledge).

**Sources.** [systemd.service(5)](https://manpages.debian.org/unstable/systemd/systemd.service.5.en.html) (`Restart=` table, `RestartSteps=` and `RestartMaxDelaySec=` "Added in version 254", restarts stop at the start limit); [systemd.unit(5)](https://manpages.debian.org/unstable/systemd/systemd.unit.5.en.html) (`StartLimitIntervalSec=`, `reset-failed`); [Red Hat: systemd automate recovery](https://www.redhat.com/sysadmin/systemd-automate-recovery); [XTLS/Xray-install README](https://github.com/XTLS/Xray-install) (paths, `xray` user).

---

## 5. `OnFailure=` alert template unit

**What and why.** When a unit really fails (restarts exhausted, or a oneshot job exits non-zero), run a tiny unit that sends the status and last log lines to the admin, immediately, instead of waiting for the next 5-minute check.

**How.**

`/etc/systemd/system/jerry-unit-failed@.service`

```ini
[Unit]
Description=Send alert: %i failed

[Service]
Type=oneshot
ExecStart=/usr/local/sbin/jerry-unit-failed %i
```

`/usr/local/sbin/jerry-unit-failed`

```bash
#!/bin/bash
u="$1"
{ systemctl status --no-pager --full -n 0 "$u" 2>&1 | head -n 12
  echo "--- last log lines ---"
  journalctl -u "$u" -n 20 --no-pager -o cat 2>&1; } | /usr/local/sbin/notify 5 "unit FAILED: $u"
```

Attach it with `OnFailure=jerry-unit-failed@%n.service` in `[Unit]` of: `xray.service` (item 4), `jerry-health.service`, `jerry-daily.service`, and any other unit you care about (drop-ins like `/etc/systemd/system/<unit>.d/50-jerry-onfailure.conf`).

Optional, all services at once: a top-level drop-in `/etc/systemd/system/service.d/50-jerry-onfailure.conf` with the same `OnFailure=` line, plus `/etc/systemd/system/jerry-unit-failed@.service.d/50-jerry-onfailure.conf` containing an empty `OnFailure=` (same file name, so it overrides the top-level one and the alert unit cannot trigger itself). systemd.unit(5) documents `type.d/` top-level drop-ins and that a same-named drop-in for a specific unit wins.

**Kind:** one-time. **Automation:** built-in (systemd). **Priority:** recommended (item 10's periodic check catches the same failures, just later).

**Debian vs Ubuntu.** Same; works on systemd 252+.

**Pitfalls.** Since systemd 240, `OnFailure=` fires only when the unit enters the "failed" state, i.e. after automatic restarts stop, not on each crash (Ubuntu bug 1849261 documents the change). So a crash that systemd fixed by restarting sends nothing; item 10 watches `NRestarts` for that. Template instances from `%n` work for plain names like `xray.service`; units that are themselves template instances (`foo@bar.service`) may need `%N`/escaping, so leave those to item 10. The all-services drop-in also fires for flaky oneshot jobs (e.g. a failed `apt-daily.service` due to a mirror outage); that may be what you want or noise.

**Sources.** [systemd.unit(5)](https://manpages.debian.org/unstable/systemd/systemd.unit.5.en.html) (OnFailure, top-level `type.d/` drop-ins); [Launchpad bug 1849261: OnFailure= and Restart= interaction, fixed upstream in systemd 240](https://bugs.launchpad.net/ubuntu/+source/systemd/+bug/1849261); [Red Hat: systemd automate recovery](https://www.redhat.com/sysadmin/systemd-automate-recovery).

---

## 6. systemd timers vs cron for the checks

**What and why.** The custom checks need a scheduler. Pick one and use it for everything.

**Comparison.**

- **systemd timer + oneshot service:** always present; each run's output and exit code land in the journal (`journalctl -u jerry-health`); `OnFailure=` works; `Persistent=true` runs a missed `OnCalendar=` job after downtime; `RandomizedDelaySec=` spreads load; `systemctl list-timers` shows last/next run; sandboxing options (`ProtectSystem=` etc.) are available; no mail system needed.
- **cron:** one line per job, familiar. But job output is only delivered by local mail (`MAILTO`), which needs an MTA; without one, failures are silent. Some minimal or cloud Debian images may not ship `cron` at all (check with `dpkg -l cron`; own knowledge, not verified per image). Packages like logcheck (`/etc/cron.d/logcheck`) and rkhunter (`/etc/cron.daily/rkhunter`) still depend on cron (verified in the noble packages).

**Recommendation:** systemd timers for all Jerry checks.

**How.** The 5-minute health job:

`/etc/systemd/system/jerry-health.service`

```ini
[Unit]
Description=Jerry health checks (5 min)
OnFailure=jerry-unit-failed@%n.service

[Service]
Type=oneshot
ExecStart=/usr/local/sbin/jerry-health
Nice=10
TimeoutStartSec=2min
```

`/etc/systemd/system/jerry-health.timer`

```ini
[Unit]
Description=Run Jerry health checks every 5 minutes

[Timer]
OnBootSec=2min
OnUnitActiveSec=5min
AccuracySec=30s

[Install]
WantedBy=timers.target
```

The daily job (`jerry-daily.service` with `ExecStart=/usr/local/sbin/jerry-daily`) uses:

```ini
[Timer]
OnCalendar=*-*-* 09:00:00
Persistent=true
RandomizedDelaySec=15min
```

Pick a time *after* `apt-daily-upgrade.timer` (Ubuntu default `OnCalendar=*-*-* 6:00` with `RandomizedDelaySec=60m`, verified locally on 24.04), so the daily check sees today's upgrade result. Weekly digest: `OnCalendar=Mon *-*-* 09:30:00`, `Persistent=true`.

Enable: `systemctl daemon-reload && systemctl enable --now jerry-health.timer jerry-daily.timer jerry-digest.timer`.

**Kind:** one-time. **Automation:** built-in. **Priority:** must (as a decision; every script item depends on it).

**Debian vs Ubuntu.** Same.

**Pitfalls.** `Persistent=` only affects `OnCalendar=` timers, not `OnUnitActiveSec=`. Timer times are in the box's time zone (often UTC on VPS images). A oneshot that hangs blocks the next run; keep `TimeoutStartSec=` and `curl --max-time`. Don't forget `[Install] WantedBy=timers.target` or the timer won't start after reboot.

**Sources.** [systemd.unit(5)](https://manpages.debian.org/unstable/systemd/systemd.unit.5.en.html); systemd.timer(5) (own knowledge for `Persistent=`, `RandomizedDelaySec=`); Ubuntu 24.04 `apt-daily-upgrade.timer` and logcheck/rkhunter package contents read locally from the noble archive.

---

## 7. Health-check framework (state, dedupe, resolved messages)

**What and why.** One script, run every 5 minutes by `jerry-health.timer`, does the fast checks (items 8, 9, 10, 13). A second, `jerry-daily`, does the slow ones (items 11, 12, 14, 16, 17). Without state, a full disk would page you every 5 minutes; so each check has a key, alerts go out only when the level changes, repeat at most once a day while the problem lasts, and a "RESOLVED" message is sent when it clears.

**How.** Skeleton for `/usr/local/sbin/jerry-health` (and `jerry-daily` uses the same helper, e.g. sourced from `/usr/local/lib/jerry/alert.sh`):

```bash
#!/bin/bash
set -u                                   # no "set -e": one failing check must not stop the rest
. /etc/jerry/health.env                  # HC_URL, thresholds, XRAY_UNIT=xray.service, ...
STATE=/var/lib/jerry-health; mkdir -p "$STATE"
problems=0

# alert KEY LEVEL(OK|WARN|CRIT) MESSAGE
alert() {
  local key=${1//\//_} level=$2 msg=$3 f now
  f="$STATE/$key.state"; now=$(date +%s)
  if [ "$level" = OK ]; then
    [ -f "$f" ] && { notify 3 "RESOLVED $1" "$msg"; rm -f "$f"; }
    return 0
  fi
  problems=$((problems+1))
  if [ ! -f "$f" ] || [ "$(cat "$f")" != "$level" ] || [ $((now - $(stat -c %Y "$f"))) -ge 86400 ]; then
    notify "$([ "$level" = CRIT ] && echo 5 || echo 4)" "$level $1" "$msg" && echo "$level" > "$f"
  fi
  return 0                               # so "cond && alert X WARN ... || alert X OK ..." stays safe
}

# ... checks from items 8, 9, 10, 13 go here ...

curl -fsS -m 10 --retry 3 -o /dev/null --data-raw "problems=$problems" "$HC_URL" || true
```

Thresholds live in `/etc/jerry/health.env` so Jerry can tune without editing code, e.g. `DISK_WARN=85 DISK_CRIT=95 MEM_AVAIL_WARN=10 SWAP_WARN=50 TRAFFIC_CAP_GIB=1000`.

**Kind:** one-time (script), ongoing (runs). **Automation:** script or timer: every 5 min (fast checks) and daily (slow checks); notifies through `notify`. **Priority:** must; it is the base of items 8-17.

**Debian vs Ubuntu.** Same. Use only bash, coreutils, `awk`, `curl`, `ss` (iproute2), `systemctl`, `journalctl`; all are present on both. On Ubuntu 26.04, test the parsing because some coreutils are Rust (uutils) there.

**Pitfalls.** If `notify` fails, the state file is not written, so the alert is retried next run (good). Keep total run time well under the 5-minute interval. Write the script so Jerry can run it by hand (`sudo jerry-health --dry-run` printing instead of sending is useful for tests). Keep state in `/var/lib`, not `/run`, so a reboot does not resend every open alert; use `/run` only for things that should reset at boot.

**Sources.** Design; no external standard covers it. Tools used are documented in their man pages.

---

## 8. Disk space and inode check

**What and why.** A full root disk breaks apt, journald, SSH logins and Xray logging. On a 10-25 GB VPS disk, logs (especially an Xray access log) or old kernels can fill it.

**How.** In `jerry-health` (every 5 min):

```bash
while read -r pct mnt; do
  pct=${pct%\%}
  lvl=OK; [ "$pct" -ge "${DISK_WARN:-85}" ] && lvl=WARN; [ "$pct" -ge "${DISK_CRIT:-95}" ] && lvl=CRIT
  alert "disk:$mnt" "$lvl" "$mnt is ${pct}% full. Top: $(du -xsh /var/log /var/cache/apt /var/lib/snapd 2>/dev/null | tr '\n' ' ')"
done < <(df -P -x tmpfs -x devtmpfs -x squashfs -x overlay -x efivarfs | awk 'NR>1 {print $5, $6}')

while read -r pct mnt; do
  pct=${pct%\%}; [ "$pct" = "-" ] && continue
  lvl=OK; [ "$pct" -ge 90 ] && lvl=WARN
  alert "inode:$mnt" "$lvl" "$mnt inodes ${pct}% used"
done < <(df -P -i -x tmpfs -x devtmpfs -x squashfs -x overlay -x efivarfs | awk 'NR>1 {print $5, $6}')
```

Add the journal's size to the message if you like: `journalctl --disk-usage`.

**Kind:** ongoing. **Automation:** script or timer, every 5 min, `notify` WARN at 85 %, CRIT at 95 %, daily repeat, RESOLVED when back under. **Priority:** must; the most common "silent" failure on small boxes.

**Debian vs Ubuntu.** Same. Ubuntu may have snap loop mounts (squashfs, excluded above).

**Pitfalls.** Don't auto-delete files to "heal" a full disk; capping logs is item work in area 4 (journald `SystemMaxUse=`, logrotate). Check `/boot` if it is a separate partition (old kernels). Xray's `access` log in `/var/log/xray/` grows fast if enabled; the installer's `--logrotate` option or `"loglevel": "warning"` with no access log avoids it (area 5).

**Sources.** df(1), own knowledge; [XTLS/Xray-install README](https://github.com/XTLS/Xray-install) (log dir, `--logrotate`).

---

## 9. Memory, swap and OOM-kill check

**What and why.** On 1-2 GB RAM, a memory leak or too many connections can push the box into swap or make the kernel kill Xray. You want to know when it happens, even if systemd restarted Xray.

**How.** In `jerry-health` (every 5 min):

```bash
read -r mt ma st sf < <(awk '/^MemTotal/{t=$2}/^MemAvailable/{a=$2}/^SwapTotal/{s=$2}/^SwapFree/{f=$2}
                             END{print t,a,s,f}' /proc/meminfo)
avail=$((ma*100/mt))
lvl=OK; [ "$avail" -lt "${MEM_AVAIL_WARN:-10}" ] && lvl=WARN; [ "$avail" -lt 5 ] && lvl=CRIT
alert mem "$lvl" "MemAvailable ${avail}%. Top: $(ps -eo rss,comm --sort=-rss | sed -n '2,4p' | tr -s ' ' | tr '\n' ';')"

if [ "$st" -gt 0 ]; then
  used=$(((st-sf)*100/st)); lvl=OK; [ "$used" -ge "${SWAP_WARN:-50}" ] && lvl=WARN
  alert swap "$lvl" "swap ${used}% used"
fi

oom=$(awk '/^oom_kill /{print $2}' /proc/vmstat); last=$(cat "$STATE/oom.last" 2>/dev/null || echo 0)
if [ "$oom" -gt "$last" ]; then
  notify 4 "OOM kill" "$(journalctl -k -S -10min --no-pager -o short -g 'Killed process|Out of memory' | tail -n 5)"
fi
echo "$oom" > "$STATE/oom.last"        # counter resets at boot; then oom < last and nothing fires
```

Optional extras: CPU steal (from `/proc/stat`; sustained >20 % means a noisy neighbour, a reason to open a ticket or move) and load average vs `nproc`. Both are low value; leave them for the weekly digest.

**Kind:** ongoing. **Automation:** script or timer, every 5 min. **Priority:** recommended (Xray is light; this mostly catches leaks and misconfiguration).

**Debian vs Ubuntu.** Same. `/proc/vmstat` `oom_kill` exists since Linux 4.13 (own knowledge).

**Pitfalls.** `MemFree` is the wrong metric (page cache); use `MemAvailable`. A box with no swap shows `SwapTotal 0`; skip the swap check then. Swap size and `vm.swappiness`, and whether to run earlyoom/systemd-oomd, are area 4. `journalctl -g` needs systemd built with PCRE2 (true on Debian/Ubuntu, own knowledge).

**Sources.** proc(5) (`MemAvailable`, own knowledge); kernel `oom_kill` counter (own knowledge).

---

## 10. Failed systemd units, Xray auto-recovery and restart counter

**What and why.** Any unit in "failed" state is something that needs a look. Xray gets two extras: a slow automatic retry after systemd gave up (so a transient problem at 3 a.m. heals itself), and a note when systemd silently restarted it (a crash you would otherwise never see).

**How.** In `jerry-health` (every 5 min):

```bash
# 1. every failed unit, one alert key per unit
failed=$(systemctl list-units --state=failed --no-legend --plain | awk '{print $1}')
for u in $failed; do
  alert "unit:$u" CRIT "$(systemctl status --no-pager -n 10 "$u" 2>&1 | head -n 20)"
done
for f in "$STATE"/unit:*.state; do
  [ -e "$f" ] || continue; u=${f##*/unit:}; u=${u%.state}
  systemctl is-failed --quiet "$u" || alert "unit:$u" OK "$u is no longer failed"
done

# 2. xray: retry at most every 15 min after the start limit was hit
X=${XRAY_UNIT:-xray.service}
if systemctl is-failed --quiet "$X"; then
  t="$STATE/xray-heal.last"
  if [ ! -f "$t" ] || [ $(( $(date +%s) - $(stat -c %Y "$t") )) -ge 900 ]; then
    touch "$t"; systemctl reset-failed "$X"; systemctl start "$X"
    notify 4 "xray auto-retry" "reset-failed + start -> $(systemctl is-active "$X")"
  fi
fi

# 3. xray: is something listening on 443?
ss -Hltn 'sport = :443' | grep -q . || alert listen443 CRIT "nothing listens on TCP 443"
ss -Hltn 'sport = :443' | grep -q . && alert listen443 OK "443 listening again"

# 4. xray: count automatic restarts
n=$(systemctl show -p NRestarts --value "$X"); o=$(cat "$STATE/xray.nrestarts" 2>/dev/null || echo 0)
[ "$n" -gt "$o" ] && notify 3 "xray restarted" "systemd restarted xray $((n-o)) time(s); see journalctl -u xray"
echo "$n" > "$STATE/xray.nrestarts"
```

**Kind:** ongoing. **Automation:** script or timer, every 5 min. **Priority:** must (failed units are the main local symptom; the Xray retry is what makes the box "forget-able").

**Debian vs Ubuntu.** Same. Ubuntu 24.04 runs SSH through `ssh.socket` by default (own knowledge), so `ssh.service` being inactive between connections is normal; only "failed" matters.

**Pitfalls.** Some units fail harmlessly on VPS images (for example a cloud-init or a hardware-related unit); fix or mask them once during setup, then keep an ignore list in `health.env` instead of learning to ignore alerts. `NRestarts` resets when the unit is started by hand; the `-gt` test then simply stores the new value. Don't auto-retry forever without telling someone: the retry above always notifies.

**Sources.** systemctl(1), [systemd.unit(5)](https://manpages.debian.org/unstable/systemd/systemd.unit.5.en.html) (`reset-failed` flushes the rate counter); `NRestarts` property (own knowledge, systemd 235+).

---

## 11. Pending reboot check

**What and why.** Kernel, libc, OpenSSL and systemd updates only take full effect after a reboot. If automatic reboots are off (or silently fail), the box runs old code for months. Alert when a reboot has been pending for days.

**How.** In `jerry-daily`:

```bash
if [ -f /run/reboot-required ]; then
  d=$(( ($(date +%s) - $(stat -c %Y /run/reboot-required)) / 86400 ))
  pk=$(sort -u /run/reboot-required.pkgs 2>/dev/null | tr '\n' ' ')
  lvl=OK; [ "$d" -ge "${REBOOT_WARN_DAYS:-3}" ] && lvl=WARN
  alert reboot "$lvl" "reboot pending for $d days (packages: $pk)"
else
  alert reboot OK "no reboot pending"
fi
if command -v needrestart >/dev/null; then
  ksta=$(needrestart -b 2>/dev/null | awk -F': ' '/^NEEDRESTART-KSTA/{print $2}')
  [ "$ksta" = 3 ] && alert kernel WARN "running kernel $(uname -r) is older than the installed one" \
                  || alert kernel OK "kernel current"
fi
```

`needrestart -b` (batch mode) never restarts anything and prints `NEEDRESTART-KSTA:` (0 unknown, 1 current, 2 ABI-compatible upgrade pending, 3 version upgrade pending) and `NEEDRESTART-SVC:` lines for services still using old libraries.

**Kind:** ongoing. **Automation:** script or timer, daily. **Priority:** recommended. If area 3 enables `Unattended-Upgrade::Automatic-Reboot "true"`, keep this check with a 2-day threshold: then it means "the automatic reboot did not happen".

**Debian vs Ubuntu.**
- Ubuntu: `/run/reboot-required` (`/var/run` is a symlink to `/run`) is written by `update-notifier-common` hooks (`/usr/share/update-notifier/notify-reboot-required`, `/etc/kernel/postinst.d/update-notifier`) and by the `unattended-upgrades` kernel hook. needrestart is installed by default on server and, since 24.04, restarts affected services automatically.
- Debian: no update-notifier. The `unattended-upgrades` package ships `/etc/kernel/postinst.d/unattended-upgrades`, which touches `/var/run/reboot-required` and appends to `reboot-required.pkgs` after a kernel install (verified in the Ubuntu package; the hook comes from the Debian-maintained upstream, so the same on Debian per own knowledge; check with `dpkg -S /etc/kernel/postinst.d/unattended-upgrades`). Library updates (libc, OpenSSL) do *not* create the flag on Debian. Install `needrestart` on Debian to get the kernel status and the list of stale services. A Debian bug asked the kernel packages themselves to touch the file, and Debian's `linux-base` source tree has a `touch-reboot-required` hook in version 4.14; which Debian release ships it was not verified.

**Pitfalls.** The flag lives on tmpfs, so it disappears at reboot (good). On Ubuntu with Livepatch, the hook may skip the flag for kernel updates that Livepatch covers (seen in the hook code). `needrestart` without `-b` can restart services when run interactively on Ubuntu; always use `-b` in scripts.

**Sources.** Package contents read locally from Ubuntu noble: `unattended-upgrades 2.9.1+nmu4ubuntu1` (`/etc/kernel/postinst.d/unattended-upgrades`), `update-notifier-common 3.192.68.2`, `needrestart 3.6-7ubuntu4.6` (`README.batch.md`, `README.Ubuntu`); [Debian bug 1010699 "linux: Please touch /run/reboot-required in postinst"](https://lists.debian.org/debian-kernel/2022/05/msg00020.html); [linux-base 4.14 touch-reboot-required (listing only, not opened)](https://sources.debian.org/src/linux-base/4.14/kernel/postinst.d/touch-reboot-required).

---

## 12. Unattended-upgrades health check

**What and why.** "Patches install themselves" is the core of set-and-forget, but it fails quietly: a broken mirror, an expired repo key, a dpkg prompt, a full disk. Key finding: on both distributions `apt-daily-upgrade.service` runs `/usr/lib/apt/apt.systemd.daily install`, which runs `unattended-upgrade` inside `if ...; then ... else debug_echo "unattended-upgrade (error)"; fi` and exits 0 anyway. So the service never enters "failed" and an `OnFailure=` hook on it is useless. But the script only touches `/var/lib/apt/periodic/upgrade-stamp` when `unattended-upgrade` succeeds (it returns 1 on failure), and `/var/lib/apt/periodic/update-stamp` only when `apt-get update` succeeds. Their age is a reliable signal.

**How.** In `jerry-daily`:

```bash
age() { echo $(( ($(date +%s) - $(stat -c %Y "$1" 2>/dev/null || echo 0)) / 86400 )); }
a=$(age /var/lib/apt/periodic/upgrade-stamp)
lvl=OK; [ "$a" -ge 3 ] && lvl=CRIT
alert uu "$lvl" "unattended-upgrade has not succeeded for $a days. $(grep -E 'ERROR|WARNING' /var/log/unattended-upgrades/unattended-upgrades.log | tail -n 5)"

a=$(age /var/lib/apt/periodic/update-stamp)
lvl=OK; [ "$a" -ge 3 ] && lvl=CRIT
alert aptupdate "$lvl" "apt-get update has not succeeded for $a days"

au=$(dpkg --audit 2>&1); [ -n "$au" ] && alert dpkg WARN "$au" || alert dpkg OK "dpkg clean"

sec=$(apt-get -s upgrade 2>/dev/null | grep -c '^Inst .*-security')
lvl=OK; [ "$sec" -gt 0 ] && [ "$(age /var/lib/apt/periodic/upgrade-stamp)" -lt 1 ] && lvl=WARN
alert secpending "$lvl" "$sec security updates pending although unattended-upgrade ran today (held or kept back?)"
```

Optional mail from unattended-upgrades itself (needs item 1's msmtp): in `/etc/apt/apt.conf.d/52jerry-unattended` set

```
Unattended-Upgrade::Mail "root";
Unattended-Upgrade::MailReport "only-on-error";
```

It uses `/usr/sbin/sendmail` if present, else `/usr/bin/mail` (verified in the script). Allowed values: `always`, `only-on-error`, `on-change`.

**Kind:** ongoing. **Automation:** script or timer, daily, after `apt-daily-upgrade.timer` has run. **Priority:** must; failed patching is the biggest silent risk.

**Debian vs Ubuntu.** Both use the same `apt.systemd.daily` logic and stamp files. Ubuntu also has `/var/lib/apt/periodic/update-success-stamp` (from `update-notifier-common`'s `15update-stamp` hook) and `/usr/lib/update-notifier/apt-check` (prints "updates;security"); Debian has neither, so use the generic stamps above. Whether unattended-upgrades is installed and enabled (`/etc/apt/apt.conf.d/20auto-upgrades`) is area 3; on Debian it is often not installed by default.

**Pitfalls.** The stamp check only makes sense when `APT::Periodic::Unattended-Upgrade "1"` is set; read it with `apt-config dump | grep Periodic` and skip otherwise. Ubuntu "phased updates" keep some `-updates` packages back on purpose; only count `-security` lines. `apt.systemd.daily` skips the upgrade (and does not touch the stamp) if `ConditionACPower=true` fails; on a VPS there is no battery so this is fine. The u-u log is at `/var/log/unattended-upgrades/unattended-upgrades.log` and dpkg output at `unattended-upgrades-dpkg.log` in the same directory.

**Sources.** `/usr/lib/apt/apt.systemd.daily` and `/usr/lib/systemd/system/apt-daily-upgrade.{service,timer}` read on Ubuntu 24.04; `unattended-upgrades 2.9.1+nmu4ubuntu1` script (`main()` returns 1 when `res.success` is false; sendmail vs mailx) and `/usr/share/unattended-upgrades/50unattended-upgrades` (Mail, MailReport) read from the noble package; `update-notifier-common` `15update-stamp`.

---

## 13. SSH and console login alerts

**What and why.** With key-only SSH, a login you did not make is the clearest sign of compromise (stolen laptop key, leaked key). Console logins through the provider's web console are rare and also worth a ping.

**How.** Two ways; pick one.

**A. Journal watcher (recommended; can ignore Jerry's own key).** In `jerry-health` (every 5 min):

```bash
cur="$STATE/ssh.cursor"
[ -f "$cur" ] || journalctl -q -n 1 -o cat --cursor-file="$cur" >/dev/null 2>&1   # first run: start from the newest entry
new=$(journalctl -q --no-pager -o short-iso --cursor-file="$cur" \
        -t sshd -t sshd-session -t login -g '^Accepted |session opened for user|ROOT LOGIN')
[ -f /etc/jerry/known-key-fps ] && new=$(printf '%s\n' "$new" | grep -v -F -f /etc/jerry/known-key-fps)
new=$(printf '%s\n' "$new" | grep -v 'pam_unix(sshd:session)' | grep -v '^$')
[ -n "$new" ] && notify 4 "login" "$new"
```

`/etc/jerry/known-key-fps` holds the `SHA256:...` fingerprints of Jerry's and the admin's keys (from `ssh-keygen -lf key.pub`); sshd logs lines like `Accepted publickey for admin from 198.51.100.7 port 50122 ssh2: ED25519 SHA256:...`. Everything else alerts: password logins, unknown keys, console logins (`login` with `session opened`). Delay: up to 5 minutes.

**B. PAM hook (instant, cannot tell keys apart).** Append to `/etc/pam.d/sshd` (and `/etc/pam.d/login` for the console):

```
session optional pam_exec.so quiet /usr/local/sbin/jerry-login-notify
```

`/usr/local/sbin/jerry-login-notify`:

```sh
#!/bin/sh
[ "$PAM_TYPE" = "open_session" ] || exit 0
mkdir -p /run/jerry-login
k=$(printf '%s_%s' "$PAM_USER" "${PAM_RHOST:-console}" | tr -c 'A-Za-z0-9._-' '_')
f=/run/jerry-login/$k
# dedupe: at most one alert per user+source per 12 h (Jerry opens many sessions)
if [ -f "$f" ] && [ $(( $(date +%s) - $(stat -c %Y "$f") )) -lt 43200 ]; then exit 0; fi
touch "$f"
( /usr/local/sbin/notify 4 "login: $PAM_USER" "from ${PAM_RHOST:-console} via $PAM_SERVICE tty=${PAM_TTY:-} at $(date -Is)" >/dev/null 2>&1 & )
exit 0
```

pam_exec exports `PAM_RHOST`, `PAM_RUSER`, `PAM_SERVICE`, `PAM_TTY`, `PAM_USER` and `PAM_TYPE` (`open_session`, `close_session`, ...). It waits for the command, so the send is pushed to the background to keep logins fast. `optional` means a broken script can never block a login.

**Why not `/etc/ssh/sshrc`:** sshd runs `~/.ssh/rc` instead of `/etc/ssh/sshrc` when the user's file exists and `PermitUserRC` is `yes` (the default), so any user can skip it; it also runs as the user, not root.

**Kind:** one-time setup, ongoing. **Automation:** script or timer (A: every 5 min) or built-in after setup (B: PAM). **Priority:** recommended. Optional: also alert on `sudo` use by non-Jerry sessions (low value with one admin).

**Debian vs Ubuntu.** OpenSSH 9.8+ (Debian 13, likely Ubuntu 26.04) logs the per-connection messages under the identifier `sshd-session`; older (Debian 12, Ubuntu 24.04 9.6p1) under `sshd`. Matching both `-t sshd -t sshd-session` covers all four. `UsePAM yes` is the Debian/Ubuntu default (needed for B). Debian 12/13 have no `/var/log/auth.log` by default, which is why A reads the journal.

**Pitfalls.** With option B, every Jerry run would alert without the dedupe. Don't block or `exit 1` in the PAM script. If Jerry's laptop has a dynamic IP, filtering by IP is weak; filter by key fingerprint (A). `--cursor-file` needs systemd 242+ (all targets have it). Treat the alert as awareness: by the time it arrives, an attacker is in; the response plan is "rebuild from Jerry" (item 24).

**Sources.** pam_exec(8) from `libpam-modules 1.5.3` (noble), read locally; sshd(8) and sshd_config(5) from `openssh-server 9.6p1` (noble), read locally (`~/.ssh/rc`, `/etc/ssh/sshrc`, `PermitUserRC` default yes, `ExposeAuthInfo`); [Red Hat bug 2315252](https://bugzilla.redhat.com/show_bug.cgi?id=2315252) (journal records with `SYSLOG_IDENTIFIER=sshd-session` after OpenSSH 9.8); [Debian fail2ban 1.1.0-8 patch `update-ssh-10.0.diff`](https://sources.debian.org/src/fail2ban/1.1.0-8/debian/patches/update-ssh-10.0.diff) (listing only); journalctl(1) (`--cursor-file`, `-g`; own knowledge).

---

## 14. Drift check (users, keys, sudoers, listening ports, units, cron)

**What and why.** Most compromises and most admin mistakes show up as a change to a short list of things: a new UID 0 account, a new key in `authorized_keys`, a new sudoers file, a new listening port, a new enabled service, timer or cron job, or `/etc/ld.so.preload` appearing. Comparing these daily against a baseline is cheap, rarely noisy, and catches more than AIDE on a box like this.

**How.** `jerry-daily` builds a snapshot and diffs it with the stored baseline:

```bash
snapshot() {
  echo "## uid0";    awk -F: '$3==0{print $1}' /etc/passwd
  echo "## shells";  awk -F: '$7 !~ /(nologin|false|sync)$/ {print $1":"$7}' /etc/passwd
  echo "## keys";    sha256sum /root/.ssh/authorized_keys* /home/*/.ssh/authorized_keys* 2>/dev/null
  echo "## sudo";    sha256sum /etc/sudoers /etc/sudoers.d/* 2>/dev/null
  echo "## sshd";    sshd -T 2>/dev/null | sort | sha256sum
  echo "## listen";  ss -Htulpn | awk '{print $1, $5, $7}' | sed -E 's/pid=[0-9]+,|,fd=[0-9]+//g' | sort -u
  echo "## enabled"; systemctl list-unit-files --state=enabled --no-legend | awk '{print $1}' | sort
  echo "## timers";  systemctl list-timers --all --no-legend | awk '{print $(NF-1)}' | sort
  echo "## cron";    sha256sum /etc/crontab /etc/cron.d/* /var/spool/cron/crontabs/* 2>/dev/null
  echo "## preload"; cat /etc/ld.so.preload 2>/dev/null
  echo "## xray";    sha256sum /usr/local/etc/xray/*.json /usr/local/bin/xray 2>/dev/null
}
B=/var/lib/jerry-health/baseline.txt
if [ "${1:-}" = "--rebaseline" ] || [ ! -f "$B" ]; then snapshot > "$B"; exit 0; fi
d=$(diff <(cat "$B") <(snapshot))
[ -n "$d" ] && alert drift WARN "$d" || alert drift OK "no drift"
```

Jerry calls `sudo jerry-daily --rebaseline` (or a separate `jerry-drift --rebaseline`) at the end of every change it makes, including Xray updates.

Stronger variant: Jerry itself runs the snapshot over SSH from the laptop and diffs against the baseline it keeps locally. Then a root attacker on the box cannot quietly update the baseline.

**Kind:** ongoing. **Automation:** script or timer, daily (Jerry rebaselines after its own changes). **Priority:** recommended; high signal for little code.

**Debian vs Ubuntu.** Same. Cron spool path `/var/spool/cron/crontabs/` exists only if cron is installed.

**Pitfalls.** Anything that changes on its own will be noise: exclude ephemeral listeners (e.g. a DHCP client port, if it shows up) after the first run. `xray` binary hash changes on update: rebaseline after updates. A root attacker can edit the on-box baseline; the laptop variant fixes that.

**Sources.** Design; `ss(8)`, `sshd -T` (sshd(8)), `/etc/ld.so.preload` (ld.so(8)), own knowledge.

---

## 15. Certificate and key expiry

**What and why.** Expired certificates are a classic silent outage. For this box there is usually nothing that expires:

- **REALITY** does not use a certificate of your own. The server presents the real target site's certificate, so there is no Let's Encrypt cert to renew (own knowledge of REALITY design).
- **X25519 key pair, client UUIDs, shortIds:** no expiry.
- **SSH keys:** plain keys do not expire (only SSH *certificates* do, if you use a CA, which this setup does not).

So the item is **not needed** unless you later add a domain with a TLS certificate (e.g. a fallback web page, a self-hosted ntfy). Then:

```bash
c=/etc/letsencrypt/live/<name>/fullchain.pem
openssl x509 -checkend $((14*86400)) -noout -in "$c" || alert cert WARN "$c expires within 14 days"
```

daily in `jerry-daily`. Let's Encrypt stopped sending expiry reminder emails in June 2025, so an own check is needed for any LE cert.

Things that *do* expire and need a calendar entry instead (item 26): the VPS plan/prepaid balance, a domain registration, the card on file, paid ntfy/monitoring plans.

**Kind:** one-time (decide) / ongoing if a cert exists. **Automation:** not needed; if a cert exists, script or timer daily. **Priority:** optional.

**Debian vs Ubuntu.** None.

**Pitfalls.** Don't confuse "REALITY target's cert expired" with your own: if the target site lets its cert lapse, REALITY handshakes may look odd; item 16 checks that.

**Sources.** [Let's Encrypt: Ending expiration notification emails (22 Jan 2025)](https://letsencrypt.org/2025/01/22/ending-expiration-emails/); [Let's Encrypt: expiration notification service has ended (26 Jun 2025)](https://letsencrypt.org/2025/06/26/expiration-notification-service-has-ended/).

---

## 16. REALITY target health check

**What and why.** REALITY borrows the TLS handshake of a real site (the `target` setting, called `dest` in older configs; own knowledge, check the current Xray docs) whose names are listed in `serverNames`. If that site goes away, drops TLS 1.3 or HTTP/2, or changes its certificate names, clients can break while Xray itself looks healthy. A daily check from the box catches it.

**How.** In `jerry-daily`, for the configured server name `$SNI` (Jerry knows it; or read it with `jq -r '.inbounds[].streamSettings.realitySettings.serverNames[0]' /usr/local/etc/xray/config.json`):

```bash
out=$(curl -sS -o /dev/null --max-time 10 --tlsv1.3 --http2 -w '%{http_version} %{ssl_verify_result}' "https://$SNI/" 2>&1)
[ "$out" = "2 0" ] && alert reality-target OK "$SNI ok" \
                   || alert reality-target WARN "target $SNI returned '$out' (want '2 0': HTTP/2 over TLS 1.3, cert valid)"
```

**Kind:** ongoing. **Automation:** script or timer, daily. **Priority:** recommended (cheap; protects against a failure you would otherwise debug from the client side).

**Debian vs Ubuntu.** Same; needs `curl` with HTTP/2 (standard builds have it).

**Pitfalls.** This checks the target from the server's network, not from the client's country. A target that is itself blocked in the client's country is a design question for area 5. Avoid hammering the target: once a day is enough.

**Sources.** [Xray REALITY transport docs](https://xtls.github.io/en/config/transports/reality.html) (not re-read in this session; option names from own knowledge); curl(1) `--tlsv1.3`, `--http2`, `-w` variables (own knowledge).

---

## 17. Bandwidth tracking and cap alert (vnStat)

**What and why.** Many VPS plans have a monthly traffic allowance; overage is billed or the port is throttled. A proxy uses traffic twice: each byte a client downloads comes *in* from the internet and goes *out* to the client, so in ≈ out. vnStat keeps per-interface counters that survive reboots and has a built-in `--alert` mode for scripts.

**How.**

```bash
apt install vnstat                      # 2.12 on Ubuntu 24.04 (verified); daemon vnstat.service, DB /var/lib/vnstat/vnstat.db
```

`/etc/vnstat.conf`: set `Interface "eth0"` (or leave empty for auto) and `MonthRotate <day your provider's billing month starts>` (default 1). Then `systemctl restart vnstat`.

In `jerry-daily` (`TRAFFIC_CAP_GIB` from `health.env`; use `tx` instead of `total` if the provider counts only outbound):

```bash
IF=$(ip route show default | awk '{print $5; exit}')
vnstat -i "$IF" --alert 0 3 m total "$TRAFFIC_CAP_GIB" GiB;                  [ $? -eq 1 ] && alert traffic CRIT "over cap: $(vnstat -i "$IF" --oneline)"
vnstat -i "$IF" --alert 0 2 m total "$((TRAFFIC_CAP_GIB*90/100))" GiB;       [ $? -eq 1 ] && alert traffic-est WARN "month estimate > 90% of cap"
```

`--alert output exit type condition limit unit`: output `0` = never print; exit `3` = exit 1 if the limit is exceeded, `2` = exit 1 if the month's *estimate* exceeds it; type `m` = month; condition `rx`/`tx`/`total` (or `*_estimate`). Put `vnstat -m` and `vnstat --oneline` in the weekly digest. Also enable the provider's own traffic alert in its panel, if it has one.

**Kind:** one-time (install, config), ongoing (check). **Automation:** built-in counting (vnstat daemon) + script or timer, daily. **Priority:** recommended (must if the plan has a low cap or expensive overage).

**Debian vs Ubuntu.** Same package name and paths; vnStat 2.x on all four releases (Debian versions not checked).

**Pitfalls.** vnStat counts at the interface; the provider may count differently, so compare once with the provider panel. Example: Hetzner Cloud bills only outgoing traffic ("Incoming and internal traffic is free"), in 100 MB blocks over the included amount; there, alert on `tx`, not `total`. On first install vnStat starts at zero mid-month. Interface names can change after a rebuild (`eth0` vs `ens3`); the `ip route` line above handles that. vnStat's own example `vnstat_monthly.service` pipes to `mail`, which needs an MTA; use `notify` instead.

**Sources.** vnstat(1) `--alert` and `vnstat.conf` (`MonthRotate`, `Interface`, `DatabaseDir`) from `vnstat 2.12-1` (noble), read locally; [vnstat(1) on manpages.ubuntu.com (noble)](https://manpages.ubuntu.com/manpages/noble/man1/vnstat.1.html); [Hetzner Cloud billing FAQ](https://docs.hetzner.com/cloud/billing/faq/) (outgoing-only billing).

---

## 18. Weekly digest (custom) vs logwatch / logcheck

**What and why.** Alerts tell you about problems; a short weekly summary lets you see trends and, just by arriving, proves the alert path works. If Monday's digest doesn't come, something is broken.

**How.** `/usr/local/sbin/jerry-digest`, run by `jerry-digest.timer` (`OnCalendar=Mon *-*-* 09:30:00`, `Persistent=true`), sends one low-priority `notify 2 "weekly digest"` with:

- uptime, last boot (`uptime -s`), running vs newest installed kernel;
- disk and inode use per filesystem, `MemAvailable`, swap used, `oom_kill` total;
- traffic: `vnstat -m` current month and estimate vs cap;
- updates: packages upgraded in the last 7 days (`grep -h ' upgrade ' /var/log/dpkg.log`), pending updates count, reboot pending yes/no and since when;
- SSH: accepted logins in 7 days grouped by user, IP and key (`journalctl -S -7d -t sshd -t sshd-session -g '^Accepted '`), count of failed attempts (or fail2ban totals, area 2);
- Xray: `systemctl show -p ActiveEnterTimestamp -p NRestarts xray`, `xray version | head -n 1`;
- currently failed units and open alert keys (`ls /var/lib/jerry-health/*.state`).

**logwatch and logcheck, verdict:**

- **logwatch** (7.7 on Ubuntu 24.04; Perl; daily via `/etc/cron.daily/00logwatch`; mails via the MTA): its default service configs read text logs like `/var/log/auth.log`. It has a `journalctl` helper (`LogFile = none` + `*JournalCtl = "--output=cat --unit=..."`), but each service must be set up for it. On Debian 12/13 (journald only) the out-of-the-box report is thin.
- **logcheck** (1.4.3 on Ubuntu 24.04): runs hourly from `/etc/cron.d/logcheck`, mails every log line that does not match its ignore rules. Since 1.4.2 (bookworm) it reads the systemd journal by default as well as syslog files. Useful for people who want to see "everything unusual", but it is noisy until you write ignore rules, and needs cron and an MTA.

For one box with targeted alerts (items 8-17), both are optional and mostly noise. Skip them unless the admin likes reading mail.

**Kind:** ongoing. **Automation:** script or timer, weekly. **Priority:** recommended (digest); optional (logwatch/logcheck).

**Debian vs Ubuntu.** Ubuntu 24.04 still has rsyslog files that logwatch understands; Debian 12/13 don't. The digest reads the journal and works on both. On Debian, rotated `dpkg.log` files are compressed after a week; use `zgrep` if you look further back.

**Pitfalls.** Keep the digest short (phone screen); long digests stop being read. Send it at low priority so it does not wake anyone.

**Sources.** `logwatch 7.7-1ubuntu1` (`/usr/share/logwatch/scripts/shared/journalctl`, `/etc/cron.daily/00logwatch`) and `logcheck 1.4.3` (`/etc/cron.d/logcheck`, `/etc/logcheck/logcheck.logfiles.d/journal.logfiles`, `NEWS.Debian`: "Beginning with bookworm, logcheck defaults to checking the systemd journal") read from the noble packages.

---

## 19. Heavy monitoring stacks: Netdata, Prometheus node_exporter, Monit

**What and why.** Full monitoring tools give graphs and many built-in alerts. On a single 1-2 GB proxy box they cost RAM, add listening ports and updates, and mostly duplicate items 7-17.

- **Netdata:** per-second metrics, hundreds of default alerts, notifications to many channels. Costs: a resident agent that typically uses on the order of 100+ MB RAM plus disk for its database (own knowledge, not measured); a web UI on TCP 19999 that must be bound to localhost or firewalled; the Debian/Ubuntu package lags far behind upstream (Ubuntu 24.04 ships 1.43.2) while upstream recommends its own installer; Netdata Cloud's free plan terms have changed several times (current limits not verified in this session). Verdict: optional, only if the admin wants graphs; never expose 19999.
- **Prometheus node_exporter** (`prometheus-node-exporter`, 1.7.0 in Ubuntu 24.04): small, but useless alone; it needs a Prometheus + Grafana (+ Alertmanager) server elsewhere, and it serves metrics on TCP 9100 without auth by default, so it must be firewalled or protected (TLS/basic auth via its web config). Verdict: skip unless the admin already runs Prometheus.
- **Monit** (`monit`, 5.33.0 in Ubuntu 24.04; also in Debian per own knowledge): a small C daemon with a config file (`/etc/monit/monitrc`, `/etc/monit/conf.d/`) that can check processes, ports, disk, memory and file checksums, restart services, and alert by its own SMTP client or `exec` (e.g. call `notify`). It can replace most of the custom health script with configuration. But it overlaps with systemd's own restart logic, and it is one more daemon that must stay alive (it then needs item 2/3 too). Verdict: optional; a fair alternative to item 7 if Jerry would rather render a config file than maintain a script.

**Kind:** one-time (if chosen). **Automation:** built-in (if chosen). **Priority:** optional. Honest verdict: for one small box, item 2 + 3 + the scripts of items 7-17 are lighter, easier to reason about, and enough.

**Debian vs Ubuntu.** Package names are the same; versions differ.

**Pitfalls.** Anything with a web UI is an attack surface; bind to `127.0.0.1` and use an SSH tunnel. Don't run a monitoring server on the box it monitors.

**Sources.** Package versions from the Ubuntu noble archive (`apt-cache policy`, read locally 2026-12-18); [Netdata plans page](https://learn.netdata.cloud/docs/netdata-cloud/netdata-plans) (calls the Agent open source and lists a free Community plan, but the page does not state its limits clearly; current free-plan limits unverified); `monit 1:5.33.0-2build2` package contents.

---

## 20. Intrusion and integrity tools: auditd, AIDE, rkhunter, chkrootkit, Lynis, `dpkg --verify`

**What and why.** These tools promise to detect intrusions. On one VPS with key-only SSH, automatic updates, login alerts (item 13) and a drift check (item 14), their extra value is small and their noise is large. Honest verdicts:

- **auditd** (`apt install auditd`; rules in `/etc/audit/rules.d/*.rules`; logs `/var/log/audit/audit.log`): records syscalls and file accesses for forensics. It does not alert by itself, logs stay on the box an attacker controls, and good rules take effort. CIS benchmarks require it (area 7). Verdict: skip, unless you need CIS compliance or ship the logs off-box.
- **AIDE** (`aide` + `aide-common`; init with `aideinit` (Debian/Ubuntu helper) which writes `/var/lib/aide/aide.db.new`, copy to `aide.db`; daily run via `dailyaidecheck.timer` at 01:50 with up to 2 h random delay, mails a report): detects file changes. Every unattended upgrade changes files under `/usr`, so reports are noisy unless you update the database after each upgrade, and a root attacker can update the database too. Verdict: optional. If used, keep a hash of `aide.db` off-box (Jerry) and treat reports as a weekly read, not an alert.
- **rkhunter** (1.4.6, the last upstream release dates from 2018, own knowledge): runs from `/etc/cron.daily/rkhunter` and `/etc/cron.weekly/rkhunter` (needs cron and an MTA); Debian disables its web updates (`WEB_CMD="/bin/false"`, `UPDATE_MIRRORS=0`); its README lists known false positives; file-property checks need `rkhunter --propupd` after package upgrades. Verdict: skip.
- **chkrootkit** (0.58b in Ubuntu 24.04): signature checks for old rootkits, known for false positives. Verdict: skip.
- **Lynis** (3.0.9 in Ubuntu 24.04; distro versions lag upstream): an audit, not a detector. Useful as a periodic hardening report: `lynis audit system --quick --no-colors`, then read `/var/log/lynis-report.dat` (`hardening_index=`, `warning[]=`, `suggestion[]=`). Verdict: optional, run by Jerry monthly or after big changes and compare the index; no need for a timer on the box. Details belong to area 7.
- **`dpkg --verify`** (built in; `debsums` package for more): compares installed files with the package's recorded MD5 sums. Lines with `c` are config files you changed (expected). Cheap, a few seconds. Verdict: optional, monthly via Jerry; a root attacker can still fake it.

**Kind:** one-time (if chosen) / ongoing. **Automation:** built-in timers/cron if installed; for Lynis and `dpkg --verify`, a monthly Jerry run (human reads). **Priority:** optional. The time is better spent on items 13, 14, 23 and 24.

**Debian vs Ubuntu.** Same packages. AIDE's daily timer was verified in Ubuntu 24.04's `aide-common 0.18.6` (`/usr/lib/systemd/system/dailyaidecheck.timer`); Debian 12/13 versions not checked.

**Pitfalls.** All of these mail root; without item 1's MTA their reports go nowhere and give a false sense of safety. Running them on a 1 GB box during the day may cause short CPU and I/O spikes.

**Sources.** `aide-common 0.18.6-2ubuntu0.1`, `rkhunter 1.4.6-12` (`/etc/rkhunter.conf`, `README.Debian`), `chkrootkit 0.58b-1`, `lynis 3.0.9-1` package contents and versions from the noble archive, read locally.

---

## 21. OS-level self-healing: reboot on kernel panic, watchdog

**What and why.** If the kernel panics, the default is to hang forever. One sysctl makes it reboot after a few seconds, so the box comes back without a human opening the web console.

**How.** `/etc/sysctl.d/90-jerry-panic.conf`:

```
kernel.panic = 10
kernel.panic_on_oops = 1
```

then `sysctl --system`. Optional hardware watchdog: only if `ls /dev/watchdog*` shows a device (many KVM VPS have none; the i6300esb virtual watchdog must be added by the provider). Then set `RuntimeWatchdogSec=30s` in `/etc/systemd/system.conf.d/90-jerry-watchdog.conf` (`[Manager]` section). Provider-side "restart the VM if the host fails" is usually automatic and not configurable.

**Kind:** one-time. **Automation:** built-in. **Priority:** optional (panics are rare on KVM; the external monitor tells you anyway). `panic_on_oops=1` turns some survivable bugs into reboots; skip it if you prefer the box to limp on.

**Debian vs Ubuntu.** Same keys. Ubuntu's default for `kernel.panic` may already be non-zero on some images (own knowledge; check `sysctl kernel.panic`).

**Pitfalls.** Area 5 owns the sysctl files; coordinate so there is one place for sysctl settings. A reboot loop after a bad kernel is still a human job (web console, older kernel in GRUB).

**Sources.** Kernel sysctl documentation (`kernel.panic`, `panic_on_oops`) and systemd-system.conf(5) `RuntimeWatchdogSec=` (own knowledge, not re-checked).

---

## 22. Provider snapshots and automatic backups

**What and why.** A provider snapshot is a full disk image you can restore or clone in minutes. It is the fastest undo for a risky change (release upgrade, firewall change that locks you out) and a cheap second layer behind Jerry.

**How.**
- Take a **manual snapshot** after the first full setup is verified, and **before** risky changes (Debian 12 → 13, Ubuntu 24.04 → 26.04, big Jerry refactors). Delete old ones.
- **Automatic backups** are an extra on most providers, priced as a percentage of the server price. Verified examples: Hetzner Cloud charges a flat 20 % of the server price for backups, taken daily into 7 rotating slots; its snapshots are manual, kept until deleted, and billed per GB per month of compressed size. DigitalOcean Basic Droplets: weekly backups +20 %, daily backups +30 % of the Droplet price. Neither includes attached volumes (Hetzner). Other providers: check their price page; some small hosts include a few free manual snapshots.
- Optional: many providers have a CLI/API (e.g. Hetzner `hcloud`, DigitalOcean `doctl`) so Jerry can trigger "snapshot before change" itself.

**Kind:** one-time per change; ongoing if automatic. **Automation:** built-in (if the provider's automatic backups are on) or human/Jerry (manual snapshots). **Priority:** recommended (manual snapshots before risky changes); optional (paid automatic backups, since the box has almost no unique data).

**Debian vs Ubuntu.** None.

**Pitfalls.** Snapshots live at the same provider: they do not help if the account is suspended or closed, and restoring onto the *same* server keeps the same IP (useless if the IP is blocked). Restoring a snapshot also restores any compromise or mistake it contains. Some snapshots are crash-consistent only; fine for this box (no database).

**Sources.** [Hetzner Cloud billing FAQ](https://docs.hetzner.com/cloud/billing/faq/) (backups 20 % flat, snapshots per GB per month); [Hetzner backups/snapshots overview](https://docs.hetzner.com/cloud/servers/backups-snapshots/overview/) (7 daily slots, snapshots manual, volumes excluded); [DigitalOcean backups pricing](https://docs.digitalocean.com/products/backups/details/pricing/) (weekly 20 %, daily 30 %). Other providers not checked.

---

## 23. Off-box config backup pulled by Jerry

**What and why.** The box holds a few things you cannot easily recreate or that are annoying to change on all clients: the Xray config with the REALITY private key and client UUIDs, the SSH host keys (so `known_hosts` on the laptop stays valid after a rebuild), and the admin's `authorized_keys`. A pull from the laptop keeps backup credentials off the box, so an attacker on the box cannot delete the backups.

**What to back up.**

| Path | Why |
|---|---|
| `/usr/local/etc/xray/` | `config.json`: UUIDs, REALITY `privateKey`, `shortIds`, `serverNames` (secret) |
| `/etc/systemd/system/` (`xray.service.d/`, `jerry-*`) | restart policy, timers |
| `/etc/ssh/ssh_host_*` | host identity; keep `known_hosts` valid after rebuild (secret) |
| `/etc/ssh/sshd_config`, `/etc/ssh/sshd_config.d/` | SSH policy |
| `/root/.ssh/authorized_keys`, `/home/*/.ssh/authorized_keys` | who can log in |
| `/etc/jerry/` | notify tokens, healthchecks URLs, thresholds, key fingerprints (secret) |
| `/usr/local/sbin/`, `/usr/local/lib/jerry/` | check scripts |
| firewall config (`/etc/ufw/` or `/etc/nftables.conf`), `/etc/fail2ban/jail.local` | area 2 |
| `/etc/apt/apt.conf.d/` local files, `/etc/sysctl.d/`, `/etc/systemd/journald.conf.d/` | areas 3-5 |
| `/var/lib/vnstat/` | traffic history (optional) |
| output of `apt-mark showmanual` | list of installed packages |

Simplest rule: all of `/etc` (a few MB), `/usr/local`, `/root/.ssh`, `/home/*/.ssh`, `/var/lib/vnstat`.

**How (on the laptop, by Jerry):**

```bash
ssh vps1 'sudo sh -c "tar --numeric-owner -czf - /etc /usr/local /root/.ssh /home/*/.ssh /var/lib/vnstat 2>/dev/null; apt-mark showmanual >&2"' \
  2> ~/jerry/backups/vps1-$(date +%F).manual.txt \
  | age -r "$(cat ~/jerry/backup-recipient.txt)" > ~/jerry/backups/vps1-$(date +%F).tar.gz.age
curl -fsS -m 10 https://hc-ping.com/<backup-uuid> >/dev/null      # item 3, optional
```

(`age` or `gpg` for encryption at rest; keep the identity file off the laptop's synced folders or protected by a passphrase.) Keep the last 5-10 copies. Run after every Jerry change and at least monthly. Make sure the laptop's own backup (or a second encrypted copy in cloud storage) includes `~/jerry/`.

Push alternative (only if the laptop is rarely on): `restic` or `borg` from the box to object storage or a storage box, with an append-only key. More moving parts and credentials on the box; not needed for a config-only server.

**Kind:** ongoing. **Automation:** script or timer on the laptop side (Jerry), after each change and monthly; a healthchecks "backup" check with a 7-35 day period notices if it stops. **Priority:** must.

**Debian vs Ubuntu.** Same paths. Ubuntu 26.04's `sudo` is sudo-rs; non-interactive `sudo` for Jerry's user works the same way in principle (sudoers policy is area 1; own knowledge, not tested).

**Pitfalls.** The tarball holds secrets (REALITY private key, SSH host keys, tokens): never store it unencrypted or in a public repo. `sudo` must work without a TTY/password for this one command (area 1 decides how). Don't restore `/etc` wholesale onto a different OS version; restore single files. If you generated keys on the server, the backup is the *only* copy until Jerry pulls it: pull right after setup.

**Sources.** [XTLS/Xray-install README](https://github.com/XTLS/Xray-install) (config path); tar(1), [age](https://github.com/FiloSottile/age) (own knowledge, not re-checked).

---

## 24. Rebuild-from-Jerry as the main recovery path, plus a drill

**What and why.** For this box, "restore" is usually the wrong idea. It holds almost no unique data; the most likely disaster (IP blocked) needs a *new* server with a new IP anyway; and after a suspected compromise you want a clean install, not a copy of the compromised disk. So the real backup is: Jerry's code + Jerry's encrypted secrets + item 23's tarball for the odd file.

**How.**
1. Jerry is the source of truth for every config file it writes (templates in git on the laptop).
2. Generate secrets on the laptop where possible (`xray uuid`, `xray x25519` run locally; healthchecks UUIDs and ntfy topic created by the admin) and store them encrypted (e.g. `age`, `sops`, `pass`). If a secret is generated on the server, Jerry pulls it right after.
3. Decide per rebuild: **reuse** keys/UUIDs (clients only need the new address) or **rotate** them (after suspected compromise).
4. Optionally restore the SSH host keys from item 23 so `known_hosts` stays valid; or have Jerry update `known_hosts` on purpose.
5. **Drill:** after Jerry works end to end, and then every 6-12 months: rent a fresh VPS, run Jerry, connect a real client, check alerts arrive (`notify` test, healthchecks ping, UptimeRobot), write down how long it took, delete the VPS. This is the only proof the backup works.

**Kind:** one-time (design) + periodic drill. **Automation:** human (drill every 6-12 months, ~30-60 minutes). **Priority:** must.

**Debian vs Ubuntu.** Jerry must handle the differences listed in this file (log identifiers, needrestart, rsyslog, systemd version), and the drill is the moment to test a newer release (e.g. Debian 13 or Ubuntu 26.04).

**Pitfalls.** Monitoring objects outside the box (UptimeRobot monitor IP, healthchecks.io checks, DNS records if any) must be updated for the new IP; put that step in Jerry's rebuild checklist. Cancel the old VPS only after the new one works. Keep at least one copy of the secrets somewhere other than the laptop.

**Sources.** Design recommendation; no external source.

---

## 25. Detecting that the IP is blocked from the client's country

**What and why.** For a proxy box the most likely "outage" is not a crash but the IP being blocked or throttled in the client's country. UptimeRobot (US/EU probes) and healthchecks.io (outbound from the box) will stay green. Only a check from *inside* that country can see it.

**How (human and external):**
- **Main signal (human):** the client stops working while items 2 and 3 are green. Write that rule down: "client broken + monitors green = probably blocked, not broken".
- **Laptop check (Jerry):** the laptop is usually in the client's country. A `jerry check` command can do a TCP connect to `<ip>:443` and to the SSH port (`nc -vz -w 5 <ip> 443`), plus SSH reachability, and print "reachable from here: yes/no". If it fails here but the external monitor says up, the IP is likely blocked.
- **In-country probe (optional):** an Uptime Kuma instance or a tiny timer on a device at home (Raspberry Pi, router, NAS) inside the country, doing a TCP check every 5-15 min and alerting through ntfy/email.
- **Public multi-country checkers (human, ad hoc):** web tools that run ping/TCP checks from nodes in many countries, and measurement projects with in-country probes (RIPE Atlas needs credits; OONI publishes censorship measurements per country). Which countries they cover changes; not verified in this session.

Note that blocking can be partial: some ISPs only, mobile but not home lines, throttling instead of a hard block, or protocol-level interference. A TCP connect that succeeds does not prove the proxy works; a real client connection is the true test. Response: get a new IP (some providers sell an IP change; otherwise rebuild a new VPS with Jerry, item 24) and update clients.

**Kind:** ongoing. **Automation:** human (weekly glance, and whenever the client fails) + optional script or timer on an in-country device. **Priority:** must (it is the main failure mode of this kind of box).

**Debian vs Ubuntu.** None.

**Pitfalls.** Don't run the in-country check through the proxy itself. Very frequent probing from one home IP to the server is a pattern of its own; every 5-15 minutes is plenty.

**Sources.** Design; probes are described from own knowledge (no circumvention details needed or given).

---

## 26. Billing, account and provider-mail awareness

**What and why.** "Forgotten" boxes often die for non-technical reasons: expired card, empty prepaid balance, unanswered abuse complaint (a proxy can attract them), or a provider notice about maintenance or a forced migration sent to an unread mailbox.

**How.** One-time: make sure the provider account email (and the UptimeRobot, healthchecks.io, ntfy, DNS registrar accounts) goes to an inbox the admin reads, ideally forwarded to the same phone channel; turn on 2FA on the provider account; turn on auto-renew or set a calendar reminder 2 weeks before the plan or prepaid balance runs out; note card expiry dates. Ongoing: answer abuse emails within the provider's deadline.

**Kind:** one-time + ongoing. **Automation:** human (calendar reminders; monthly glance at billing). **Priority:** must.

**Debian vs Ubuntu.** None.

**Pitfalls.** Free monitoring accounts can be closed for inactivity or terms changes; the weekly digest (item 18) and the monthly review (item 27) catch that. Provider snapshots and backups are lost with the account; item 23's off-box copy is not.

**Sources.** Own experience/knowledge; provider-specific terms not checked.

---

## 27. Monthly and quarterly human review

**What and why.** Automation covers known failure modes. A short, regular look catches the rest and keeps the alert system honest.

**Monthly (10-15 minutes; Jerry can collect most of it with one `jerry review` command):**
1. Did the last 4 weekly digests arrive? (If not, fix the notify path first.)
2. healthchecks.io and UptimeRobot dashboards: any downtime or late pings this month? Do the checks still exist (free-tier changes)?
3. `systemctl --failed` empty; `ls /var/lib/jerry-health/*.state` shows no stale open alerts.
4. Updates: `/var/log/unattended-upgrades/unattended-upgrades.log` has recent successful runs; `apt list --upgradable`; reboot pending?
5. Disk, memory, swap trend from the digests; `journalctl --disk-usage`.
6. Traffic: `vnstat -m` vs the plan cap and vs the provider's panel.
7. Logins: `journalctl -S -30d -t sshd -t sshd-session -g '^Accepted '`: only known keys and IPs? `last -n 20`.
8. Drift: any unexplained drift alerts this month? Rebaseline if all explained.
9. Xray: version vs latest upstream release (area 5 decides how to update); `NRestarts` reasonable?
10. Client works from the client's country (item 25).
11. Billing: balance/renewal date, card expiry, provider emails read (item 26).
12. Pull a fresh backup (item 23) if Jerry hasn't in the last month.

**Quarterly (30-45 minutes):**
1. Send a test alert through every channel (`notify 5 "test"`, pause a healthchecks check, stop Xray for 6 minutes to see UptimeRobot fire).
2. Run Lynis (and optionally `dpkg --verify`) via Jerry; compare the hardening index with last time.
3. Check OS support dates and the next release upgrade window (area 3).
4. Review thresholds and ignore lists; delete what nobody acted on.
5. Delete old snapshots and backup copies beyond retention; check snapshot costs.
6. Re-read free-tier limits of the services used (UptimeRobot, healthchecks.io, ntfy.sh); they change.
7. Every 6-12 months instead: the rebuild drill (item 24).

**Kind:** ongoing. **Automation:** human (monthly ~15 min, quarterly ~45 min, yearly drill ~60 min); Jerry can automate data collection. **Priority:** must.

**Debian vs Ubuntu.** On Ubuntu 24.04 `/var/log/auth.log` is also available for step 7; on Debian 12/13 use the journal.

**Pitfalls.** A review that takes an hour won't happen; keep the monthly list on one screen and let Jerry print it.

**Sources.** Design.

---

## Cross-area notes (for the lead)

- Area 3: unattended-upgrades must be installed and enabled for item 12; if Automatic-Reboot is enabled, item 11 becomes "reboot did not happen within 2 days". `apt.systemd.daily` swallows u-u's exit code (verified), so area 3 should not rely on `OnFailure=` for upgrades.
- Area 4: journald persistence and `SystemMaxUse=`, logrotate for `/var/log/xray/`, swap/swappiness and earlyoom/systemd-oomd; items 8, 9, 13 and 18 read the journal, so it must be persistent across reboots to be useful.
- Area 5: Xray restart drop-in (item 4) and sysctl `kernel.panic` (item 21) touch area 5's files; Xray access log should be off or rotated; REALITY `target`/`serverNames` choice feeds item 16.
- Area 1/2: Jerry's `sudo` must run non-interactively for backups (item 23) and checks; key fingerprints of Jerry/admin keys feed item 13; external monitors (item 2) must be allowed by the firewall/fail2ban; ICMP handling decides whether a ping monitor is possible.
- Area 7: Lynis, AIDE, auditd scheduling and CIS needs overlap item 20; cloud-init or installer scripts must not overwrite `/etc/systemd/system/xray.service.d/` drop-ins.
