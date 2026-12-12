from dataclasses import dataclass
import declarations

#The config values, are categorized into 3 buckets. 
# 1. Declared : Decided by Jerry , read off declarations.py
# 2. User_Input : User provides them, read off SOMEPLACE #TODO
# 3. Generated : Jerry runs command, grabs the answers and stores them.

@dataclass(frozen=True, slots=True)
class Declared:
    lst_port: int = declarations.LST_PORT
    protocol: str = declarations.PROTOCOL


@dataclass(frozen=True, slots=True)
class User_Input:
    decoy: str


@dataclass(frozen=True, slots=True)
class Generated:
    uuid: str


# Bring them together here
@dataclass(frozen=True, slots=True)
class Value:

    dec: Declared
    inp: User_Input
    gen: Generated