# My Notes

## Pass 3

1. Clean dev notes : Must be cleaned , and turned into a clear ... to do / checklist , so I can refer to it for finishing V1 (scope / mandate style?) without having to go back to my read me which is full of stuff.
2. V2 Notes get a dedicated file
3. Documentation restructure : A: README (proper, trimmed and readable) + Detailed Docs (style B , meaning, the stuff not used , are taken out) + FYI stuff (So , it reduces the clutter , and I stop having to maintain doc for unused stuff )
4. The ReadMe : Would have have the ... like, 1 full overview, only keys used?
5. Docs : maybe... like, have the long doc as the source, but also break it down into multiple files as well for quick access ? ( where is Foam and embed when you need it on GH )
6. Review for correctness / new stuff that might have been missed
7. Review for tone / sloppiness on content.
8. Dev notes right now , is a dumpster fire. Need to organize this as well. The ideal end product is : A full checklist in proper order, so , I know once I check off the items , the project V1 is done without me worrying about : did I do X ? Was Y dropped?
9. Last step / Pass 4 -> Internal project notes (Claude), cuz I did take a bunch of notes and what not that is inside the project kept by Claude.
10. Possibly reframe the docs , cuz, I learned this later, and it could have been lingering in the framing of the doc. used to think : jerry cooks the full client config . BUT, nah -> Jerry worries about the URI , the rest is the job of the client. So ... those sections ... sorta need this third entity, the client. Jerry config cooker + URI cooker + Client (the program's settings, not a written line...)
11. made a decision change -> finalRule (freedom's firewall) becomes the guard against Iran , the only geoip gate. That gets rid of BlackHole and routing completely. It's also easier to update once release updates. Need to review this and make sure the old thing got purged / refactored properly.
12. The dev notes, for pass 2 , are sorta ... dumpy , chaotic. It's fine , I wanted to make sure that I did not miss stuff rather than taking clean notes. That part is for Pass 3 to fix. The only proper note section , is this, ##Pass 3. The rest , just quick notes.



## Values

### user_inputs

1. The IP address of the server
2. The decoy website -- Make sure a big fat warning on the target input thing is displayed regarding the ASN point.
3. Jerry must take the name from the decoy website user input, and also place it in names form the server. The URI part, is taken care of from the target earlier.
4. Dns servers is also user input


### generate_values

1. UUID ( used in server and client ).
2. xray vlessenc for the Server and Clinet String ( choosing the x255519 pair for V1 )
3. For the target on reality, don't forget that port needs to be appended.
4. KEY PAIRS since we might need multiple pairs of key , to not fuck it up , let's ... well , give them names and list them? When figuring out the code of course ... And putting the wrong key in wrong place , is recipe for subtle bugs that will haunt me.
5. Need a pair of  xray x25519 for reality , 1.5.4.5 -- public goes client , private pinned to the server.
6. Need to gen short ID "openssl rand -hex 8" for the reality short ID (session token) -- heads up : the client uses a diff key `sid` vs. "shortIds"




### config_cooker

1. 

### uri_cooker

1. THE CLIENT NEEDS type = tcp!
2. The URI needs `sni=<decoy domain>`, always written. Without it the client falls back to the server's IP address and fails the name check.

### research

Questions that reading can answer, to make sure a ruling is solid.

### other

- On the set-up ... maybe warn the user about the DNS enforcement ? I dk, maybe premature, cuz no DNS configured yet. 

- when the `dns` section (3) is written, check the manual's loop warning. Reaching the resolver must not require resolving the resolver's own name through itself.


- Geodata file: the `finalRules` rule (README 2.1.3.4) reads `geoip:ir` from `geoip.dat`. The file ships in every Xray release package and must be in Xray's resource directory on the server. Jerry does not write the `geodata` module, so nothing refreshes the file while Xray runs. Build time: confirm the file is present after the install. V2: decide how the file is kept current.


In V2 -> box exists, so , no need to install on local as well.
In V1 -> need a work around

V1. Need a workaround for uuid gen.

#### 2. Test Suite

The README states how the built config behaves. A test suite checks those statements against a running server, so that "green for X" in the Version Checker rests on tests and not on reading.

When to build it: not decided. Until then, tests are collected here as the walk finds them.

1. UDP and the Iran rule (README 2.1.3.4): send one UDP flow whose first packet goes to a non-Iranian address and whose later packet goes to an Iranian address. Confirm that the later packet is blocked by `finalRules`.

2. Names blocked by the resolver (README 2.1.3.4, rule 2): through the tunnel, request a name that the NextDNS profile blocks. Confirm three things. (a) The resolver answers with `0.0.0.0`. (b) The connection is refused and closed at once. (c) With rule 2 removed from the config, the same request is still refused by Freedom's built-in default, after the 30 to 90 second hold.

3. First lookup on a fresh server (README 3.3): after the install, request a name through the tunnel and confirm that the lookup succeeds through the first entry. Then make the first entry unreachable and confirm that the second entry answers.


#### 1. Version Checker

The repo holds a flag: "green for X" (the starter config is known to work on Xray X).

A new Xray version Y comes out. You look at the update and ask:
"does anything break for my starter config?"

  no                ->  move the flag: green for Y
  yes, I have time  ->  fix the config, then green for Y
  yes, no time      ->  write a warning: known to break on Y


### declarations

1. `domainsExcluded` (1.7.4) has two parts: the manual's three names, declared in `declarations.py`, and the names in `starter_config/ech_cover_names.csv`. A reader function from another module is called inside `declarations.py` and returns both parts as one `list[str]`.
2. The CSV's columns are `provider,form,name,source,checked,comments`. `form` is `domain`, `full` or `keyword`. The config entry is `form:name`, for example `domain:cloudflare-ech.com`.
3. The path of the CSV must not depend on the directory Jerry is started from.
4. A bad row (a missing column, an unknown `form`, an empty `name`) should stop Jerry with an error, not be skipped silently.
5. Filling the file is a job for an AI agent: for each provider that deploys ECH, find its cover name and add a row. A row needs a source that states the name, and the date on which the source was read.
6. If a rebuild runs the generators again, the config gets new generated values and the URI changes as well. Acceptable in V1.



## Pass 2 jobs

1. Fix the docs. The README should read as a proper README.
2. Drop each finding into a bucket (see Buckets).

## Starter Config Builder

One program, one set of values, two outputs.

- a) `Jerry_Starter_Config`: goes to the server, Xray reads it
- b) URI / QR: stays on my PC, shown in the terminal

Where a value comes from:

- Logic: fixed by my rulings
- User Input: typed in by the user
- Gen Commands: made fresh by a command

The files in `starter_config/`:

- `user_inputs.py` and `generate_values.py` fill `value_vault.py`
- `config_cooker.py`: read vault, cook config
- `uri_cooker.py`: read vault, cook URI
