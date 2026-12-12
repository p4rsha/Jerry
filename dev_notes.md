# My Notes

## Values

### user_inputs

1. The IP address of the server
2. The decoy website -- Make sure a big fat warning on the target input thing is displayed regarding the ASN point.
3. Jerry must take the name from the decoy website user input, and also place it in names form the server. The URI part, is taken care of from the target earlier.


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

In V2 -> box exists, so , no need to install on local as well.
In V1 -> need a work around

V1. Need a workaround for uuid gen.


- Build day: test on a fresh Debian and a fresh Ubuntu. Xray starts with `tcpcongestion: bbr` set, and a live connection shows `bbr`. Per Xray's code, a kernel without `bbr` only causes an info-level log line and the system default stays, so check the algorithm on a live connection, not only that Xray starts.
- Timeouts (parked since October): Jerry leaves out `policy`, so Xray's default handshake and idle timeouts apply, and the TCP fields in `sockopt` (`tcpKeepAliveIdle`, `tcpKeepAliveInterval`, `tcpUserTimeout`) stay unwritten. To do: read what those defaults are, so that keeping them is a decision.

#### 1. Version Checker

The repo holds a flag: "green for X" (the starter config is known to work on Xray X).

A new Xray version Y comes out. You look at the update and ask:
"does anything break for my starter config?"

  no                ->  move the flag: green for Y
  yes, I have time  ->  fix the config, then green for Y
  yes, no time      ->  write a warning: known to break on Y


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
