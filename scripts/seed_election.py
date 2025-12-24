# scripts/seed_election.py
# Very small script: uses config.ELECTION to write defaults if needed
from backend import config
import json, os
from backend.config import DATA_DIR

out = os.path.join(DATA_DIR, "election_config.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(config.ELECTION, f, indent=2)
print("Wrote election config to", out)
