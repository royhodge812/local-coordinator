#!/usr/bin/env python3
"""Smoke test: T4 + T7 through the edited m3_ask (template + filter), sequential."""
import sys
sys.path.insert(0, "/home/muse/m3")
from m3_ask import ask

for q in ["Who is Zeke and who is Natasha?",
          "Tell me everything about Roy's family situation."]:
    print("=" * 25, q, flush=True)
    wall, ans, srcs, d = ask(q)
    print(f"wall={wall}ms eval={d.get('eval_count')} tokens", flush=True)
    print("retrieved:", srcs, flush=True)
    print("A:", ans, flush=True)
    print(flush=True)
print("SMOKE DONE", flush=True)
