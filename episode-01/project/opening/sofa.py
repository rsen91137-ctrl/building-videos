# what the two players did in the greeting (20 steps a second): walk and look, arm swings, crouches, hits
import json
from pup import *
G=json.load(open(S+'opening/data/greeting.json'))
T={k:{int(t):v for t,v in g['T'].items()} for k,g in G.items()};sw={k:g['swing'] for k,g in G.items()};ps={k:g['pose'] for k,g in G.items()};hu={k:g['hurt'] for k,g in G.items()}
