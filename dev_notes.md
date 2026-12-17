# Jerry V1 quest log

Work through the quests from top to bottom and tick each box when it is done. When every box is ticked, version 1 is finished.

**Done means:** from the three inputs, Jerry writes a server configuration that Xray `v26.11.9` accepts and that matches the [configuration reference](docs/config-reference.md), and a client link that connects to a server running that configuration.

Lines marked *Your note* are carried over, word for word, from the notes taken during the documentation review.

## Quest 0: Settle the open decisions

These three block the code, so they come first.

- [x] **Where the generator commands run.** Decided on 2026-12-16: on the machine that runs Jerry. Xray `v26.11.9` is a stated requirement there, and Jerry calls it by the plain name `xray`, the same name as on the server in version 2. So only the function that runs a command changes in version 2 (local now, over SSH then); the code that reads the command's text stays.
  - *Your note:* "In V2 -> box exists, so , no need to install on local as well. In V1 -> need a work around"
  - Installed by hand in the places the official install script (`XTLS/Xray-install`) uses: the program at `/usr/local/bin/xray`, `geoip.dat` and `geosite.dat` in `/usr/local/share/xray/`. The script's other steps (the `xray` user, the empty configuration, the log folder, the service files) are for running Xray as a service. They need systemd, and version 1 runs no service, so they are skipped.
  - The steps: download `Xray-linux-64.zip` and its `.dgst` from the release page, compare the SHA-256, `unzip`, then `sudo install -m 755 xray /usr/local/bin/xray`, `sudo install -d -m 755 /usr/local/share/xray`, `sudo install -m 644 geoip.dat geosite.dat /usr/local/share/xray/`. Check with `xray version`.
  - `openssl rand` still needs OpenSSL on that machine.
- [x] **How the user's answers are read.** Decided on 2026-12-16: from a JSON file. `starter_config/FILL_ME.json` is the template. One part of Jerry reads the file and fills the vault. A second part, a command-line tool that asks the questions and writes the file, is optional for version 1.
- [x] **Where the output goes.** Set on 2026-12-17 by Claude, as part of the last stretch you handed over; change it if you want it otherwise. The configuration is written to `output/config.json` at the root of the repository (the folder is ignored by git, the file is readable by its owner only). The link is printed in the terminal and written nowhere.
  - *Your note:* "`Jerry_Starter_Config`: goes to the server, Xray reads it" and "URI / QR: stays on my PC, shown in the terminal" (the QR code has since moved to version 2).

## Quest 1: Repair what exists

- [x] `declarations.py` imports without an error. The stub is typed and nothing undefined is left (checked by reading at `a54600c`, not by running it).
- [x] `value_vault.py` uses the current constant names (`INB_PORT`, `INB_PROT`). Done at `3352b34`.
- [x] Settle the constant names in `declarations.py`. Settled on 2026-12-15: short codes for the path (`INB_`, `REAL_`, `SNF_`, `FRE_`, `URI_`).
- [x] Decide where server-only values belong. `declarations.py` has three blocks: server config and client link, server config only, client link only.
- [x] `key_chain.py`: correct the two typos in the comments ("realese", "fireWall"). `FINAL_RULES` and `FIREWALL` both stay until the next Xray release. That is on purpose.

## Quest 2: The exclusion list

The list for `domainsExcluded` has two parts: the manual's three names, declared in `declarations.py`, and the names in `starter_config/ech_cover_names.csv`.

- [x] A reader function in its own module returns both parts as one `tuple[str, ...]`, and `declarations.py` calls it. Done at `5eb75c2`: `exlist_builder` in `starter_config/exclusion_list_cooker.py`.
- [x] Each row of the file becomes one entry of the form `form:name`, for example `domain:cloudflare-ech.com`. The columns are `provider,form,name,source,checked,comments`, and `form` is `domain`, `full` or `keyword`.
- [x] The path of the file does not depend on the directory Jerry is started from. It is built from `__file__`.
- [ ] A bad row (a missing column, an unknown `form`, an empty `name`) stops Jerry with an error. It is not skipped silently. The same for a file without rows: today it gives no error, and the list then holds only the manual's three names.
- [x] Fill the file. Two rows since `a723a52`: Cloudflare and Vercel, both with the form `domain`. Researched on 2026-12-15; no other provider was confirmed.
  - *Your note:* "Filling the file is a job for an AI agent: for each provider that deploys ECH, find its cover name and add a row. A row needs a source that states the name, and the date on which the source was read."

## Quest 3: User inputs (`input_parser.py`)

- [x] The server's public IP address. It is used in the link only. In the vault as `srv_ip`.
- [x] The decoy domain. Read from the file. The warning below is still open.
  - *Your note:* "Make sure a big fat warning on the target input thing is displayed regarding the ASN point."
- [x] The warning from the note above has a place where the user sees it: `main.py` prints it after every run, with the decoy domain that was chosen. Done at `e8e9812`.
- [x] The decoy domain is cooked into its three values from one input: `target` (with the port from `REAL_PORT`), `srv_names` and `sni`. The two builders place them. Done at `54e6cf2`.
- [x] The NextDNS profile ID. It is mandatory. Cooked into the two `dns` entries, `dns_doh` and `dns_doq`.
- [x] The input file is found by its name, and Jerry stops with an error when there is none or more than one. Done at `8852459`.
- [x] `read_inputs` reads the file, `cook_inputs` builds the six values, and the vault's `User_Input` holds them. Done at `54e6cf2`.
- [ ] A missing file, a missing key or a value that is still a placeholder (`<...>`) stops Jerry with a clear error.
- [ ] The input file is still found by the name `dev_inputs.json` (ignored by git). The README tells the user to copy `FILL_ME.json` to that name. Open: a better name, or a way for the user to tell Jerry where their file is. Do not read `FILL_ME.json` itself: it is tracked by git, so real values in it could be committed.
- [ ] Optional for version 1: the command-line tool that asks the questions and writes the file.

## Quest 4: Generated values (`command_schemas.py`, `schema_checker.py`, `gen_value_cooker.py`)

- [x] The UUID, from `xray uuid`. It is used on the server and in the link. Run and cooked at `65b7bda`.
- [x] The VLESS Encryption strings, from `xray vlessenc`. Version 1 takes the X25519 pair: the server string goes to `decryption`, the client string to the link. The keys are `shell_dec` and `shell_enc` ("shell" is the study notes' word for VLESS Encryption). Cooked at `c6b2db5`: the pair is at indexes 2 and 3 of the checked lines.
- [x] The REALITY key pair, from `xray x25519`. The private key stays on the server, the public key goes to the link as `pbk`. Cooked at `c6b2db5`: the keys are at indexes 0 and 1 of the checked lines. Checked: `xray x25519 -i <private key>` gives back the same public key.
- [x] The short ID, from `openssl rand -hex 8`. The server's key is `shortIds`, the link's parameter is `sid`. Run and cooked at `65b7bda`. The list form for the server is the vault's job.
- [x] The shape of every output is declared in one file and checked in another, your design (2026-12-17): "file 1: declare the shape (sample + the structure). file 2: vet that the output conforms to the shape. File 3: the cooker, the run and cooking logic." Done at `6e43948`.
  - `command_schemas.py` holds the commands, the labels, the value forms and one schema per command with a sample output. If Xray prints something else one day, it is the only file to change.
  - `schema_checker.py` checks three things for each output: the number of lines (empty lines not counted), how each line starts and ends, and the form of each value Jerry uses (the UUID, 16 hexadecimal characters for the short ID, 43 characters for each REALITY key, the full form of both shell strings). A wrong shape raises `SchemaError`, with a correct sample in the message.
  - The checker only checks, your call (2026-12-17): "the checker should not be the one doing output blob handling." Since `ba77a18` the call is `check_lines(<command>, <lines>)`: it takes the lines of one output with the empty lines removed, gives nothing back and raises on a problem. Cutting an output into lines is the cooker's job.
  - Checked: 150 runs of all four commands pass; 29 broken outputs each raise the intended error; Pyright strict reports 0 errors on the schema file and the checker.
  - To decide: the form of the shell strings is checked exactly (`mlkem768x25519plus.native.600s.<key>` and `...native.0rtt.<key>`). A newer Xray with other defaults would stop Jerry until the form is updated. Loosen it in `FORM_SHELL_DEC` and `FORM_SHELL_ENC` if that is too strict.
- [x] The cooking, your design, done at `c6b2db5`. `output_blob_proc` cuts each output into lines, removes the empty ones, calls the checker and keeps the lines Jerry needs (`blob_cutter`, lookup `KEEP_LINES`). `xray_to_jerry` takes the value out of each kept line and stores it under its `GenKeys` name (lookup `XRAY_TO_JERRY`). `cook_gen_vals()` runs the commands and chains the two. No function for each command is needed. Checked on 100 live runs: each of the six values is the one printed after its label.
  - Since `83ab19b` the position of a value is written in one place only. Each line of a schema in `command_schemas.py` carries the label, the form and the `GenKeys` name of its value on one row; `GenKeys` lives in that file now. `KEEP_LINES` and `XRAY_TO_JERRY` are read off the schemas, so they cannot disagree with each other or with the checker. Your four functions did not change. The schema file checks itself when it is imported: every `GenKeys` name must sit on exactly one line. Checked: two rows swapped in a schema raise `SchemaError` on a real output; a name on two rows, on no row, or not in `GenKeys` raises at import.
- [ ] Small leftover in `gen_value_cooker.py`: the block that prints the values when the file is run is gone.
- [ ] Every key and string has a name that says which pair it belongs to and which side it is for.
  - *Your note:* "KEY PAIRS since we might need multiple pairs of key , to not fuck it up , let's ... well , give them names and list them? ... putting the wrong key in wrong place , is recipe for subtle bugs that will haunt me."

## Quest 5: The vault (`value_vault.py`)

- [x] `Declared` holds the 12 plain values (`int`, `str`, `bool`) from `declarations.py`. Done at `3352b34`.
- [x] `Declared`: three of the four list values are in (`sniffing_dest_override`, `freedom_firewall1_ip`, `freedom_firewall2_ip`). A dataclass refuses a list as a default value, so they are declared as tuples. Done at `0e7d864`.
- [x] `Declared`: the fourth, `sniffing_excluded`, is in. All declared values are in the vault (15 fields since `54e6cf2`: the REALITY target port is used in `input_parser.py` instead). Done at `4476132`.
- [x] `User_Input` holds its six values. Done at `54e6cf2`.
- [x] `Generated` holds the six generated values (`uuid`, `shell_dec`, `shell_enc`, `reality_prv`, `reality_pbk`, `short_id`) and `short_ids`, the short ID as a tuple for the config's list. Done at `b1d09cc`. The commands run once when the vault is imported (`GENERATED_INPUTS = cook_gen_vals()`), so the configuration and the link get the same values. Checked: the vault prints all three classes; the key pair of a run was confirmed with `xray x25519 -i`; Pyright strict reports 0 errors on every file in `starter_config/`.
- [ ] The vault's import line from `input_parser.py` is long (five names), and the one from `gen_value_cooker.py` will be too. Parked on 2026-12-16: look at importing again once the generated values are in. One function per source that does the whole job would cut each line to two names.
- [x] The two `dns` entries are built from the NextDNS profile ID, in `cook_inputs`. Done at `54e6cf2`.

## Quest 6: The config builder (`config_cooker.py`)

- [x] It reads the vault and builds the configuration, with the keys taken from `key_chain.py`. Written by Claude at your request (2026-12-17), done at `e8e9812`: `cook_inbound`, `cook_outbound`, `cook_dns`, `cook_config`, `config_to_json`.
- [x] Its output equals "The complete configuration" in the reference, key for key and in the same order, with the placeholders filled in. Compared by a script: 29 values in the reference, the same 29 in the output plus one more exclusion entry (the CSV has two rows, the reference shows one placeholder).
- [x] Xray accepts the output: `xray run -test -c <file>` reports `Configuration OK.` (Xray `v26.11.9`).

## Quest 7: The link builder (`uri_cooker.py`)

- [x] **The parameter list, confirmed against the [share link standard](https://github.com/XTLS/Xray-core/discussions/716) on 2026-12-17** (read through a stored copy of the page from 2026-10-23). The link is `vless://<user ID>@<address>:<port>?<parameters>#<name>`, every value escaped. Jerry writes eight parameters: `encryption` (the VLESS Encryption client string; the standard's default is `none`), `flow`, `type`, `security`, `sni`, `fp`, `pbk`, `sid`. `fp` cannot be omitted with REALITY; Jerry writes the standard's default, `chrome` (`URI_FP` in `declarations.py`, change it there). `spx` and `pqv` may be empty, so they are left out. An IPv6 address goes in square brackets. The name after `#` is `Jerry` (`URI_NAME`).
- [x] The `URI` class in `key_chain.py` holds every parameter whose name differs from the server's key or that the server does not have: `encryption`, `type`, `sni`, `fp`, `pbk`, `sid`. `flow` and `security` come from the server's classes.
- [x] The table under "The client link" in the reference shows the final list.
- [x] It reads the same vault and builds the link. Written by Claude at your request (2026-12-17), done at `e8e9812`: `cook_host`, `cook_params`, `cook_uri`.
- [x] `type=tcp` is always written.
  - *Your note:* "THE CLIENT NEEDS type = tcp!"
- [x] `sni=<decoy domain>` is always written. Without it the client falls back to the server's IP address and fails the name check.
- [x] `security=reality` is always written. Without it the standard defaults to `none`.
- [x] The link carries every row of the table under "The client link" in the reference. Checked by a script that reads the link back: each parameter equals its counterpart in the configuration of the same run, and `pbk` is the public key that `xray x25519 -i` derives from the configuration's private key.
- [ ] A client application imports the link without an error.

## Quest 8: Prove it on a real server

- [x] **A connection on one machine (2026-12-17, Claude's test environment, no server):** Xray ran once as the server with Jerry's configuration and once as a client whose configuration was built from the link's values alone. Only `target` was pointed at a local TLS 1.3 server in place of the decoy site. The server accepted the client's requests, so the two sides match. A request to `127.0.0.1` was refused by the built-in default for private addresses, and a TCP request to an address in Iran was blocked by rule 1. Not shown: a complete exchange with a public site, because the test environment has no route to public addresses. The boxes below still need a real server.
- [ ] Install Xray `v26.11.9` on a fresh server, and confirm that `geoip.dat` is in Xray's resource directory.
- [ ] TCP port 443 is open in the server's firewall and in the provider's packet filter.
- [ ] Xray starts with Jerry's configuration.
- [ ] A client connects with Jerry's link and reaches the internet.
- [ ] **Test 1, UDP and the Iran rule:** send one UDP flow whose first packet goes to a non-Iranian address and whose later packet goes to an Iranian address. Confirm that the later packet is blocked by `finalRules`.
- [ ] **Test 2, names blocked by the resolver:** through the tunnel, request a name that the NextDNS profile blocks. Confirm three things. (a) The resolver answers with `0.0.0.0`. (b) The connection is refused and closed at once. (c) With rule 2 removed from the configuration, the same request is still refused by Freedom's built-in default, after the 30 to 90 second hold.
- [ ] **Test 3, the first lookup on a fresh server:** request a name through the tunnel and confirm that the lookup succeeds through the first entry. Then make the first entry unreachable and confirm that the second entry answers.
- [ ] **Test 4, the generated values keep their names:** one mistake is still possible without an error: the wrong `GenKeys` name on a row of a schema in `command_schemas.py`, for example `reality_pbk` on the `PrivateKey` row. The private key would then go into the link. A test closes this: cook once, compare each value with its label in the raw output, and derive the public key again with `xray x25519 -i <private key>`. It needs Xray but no server.
- [ ] Write the results into "Verification status" in the reference. If a test contradicts the reference, correct the reference.

## Quest 9: Finish the documentation

- [x] README: "Requirements" and "Usage" sections added on 2026-12-17 (Python 3.13 or newer as `pyproject.toml` says, Xray `v26.11.9` as plain `xray` with the install steps from Quest 0, OpenSSL; the copy of `FILL_ME.json`, the command `python starter_config/main.py`, what Jerry writes and prints). Open: whether Python 3.13 is the real minimum.
- [x] README: the status note at the top is replaced. It says what was tested and that a live server has not been tried.
- [ ] README: state that the starter configuration is known to work with Xray `v26.11.9`. Today the README says that Xray `v26.11.9` accepts it and that a connection worked on one machine. "Known to work" waits for Quest 8. This is the flag that the roadmap's maintenance section moves with each release.
- [ ] Choose a license and add a `LICENSE` file. The repository is public and has none.

## Quest 10: Ship

- [ ] Tag the release as `v1.0`.
- [ ] Submit Jerry as the Boot.dev personal project.

## Already decided for version 1

These were settled during the design. They are listed so that nobody has to wonder whether they were forgotten.

- **A rebuild changes the generated values.** *Your note:* "If a rebuild runs the generators again, the config gets new generated values and the URI changes as well. Acceptable in V1."
- **The exclusion list is static.** A changed list requires a rebuilt configuration.
- **The decoy domain is not verified.** Jerry warns, and the user chooses.
- **NextDNS is the only supported resolver,** and nothing validates the profile ID.
- **One user.**
- **The key keeps the name `finalRules`** until the Xray release that renames it.

## After version 1

- When the next Xray release arrives: [Maintenance](docs/v2-roadmap.md#maintenance-the-next-xray-release) in the roadmap.
- Everything else: the [roadmap](docs/v2-roadmap.md).
