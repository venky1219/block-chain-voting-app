# config.py
import os
from datetime import timedelta

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

CHAIN_FILE = os.path.join(DATA_DIR, "chain.json")
VOTES_FILE = os.path.join(DATA_DIR, "votes.json")

# Salt for anonymizing voter tokens
TOKEN_SALT = os.environ.get(
    "TOKEN_SALT",
    "replace_this_with_a_secure_random_value"
)

# -------------------------
# VOTER ID CONFIGURATION
# -------------------------
VOTER_ID_PREFIX = "KAR"
VOTER_ID_START = 1
VOTER_ID_END = 1000

def generate_voter_ids():
    return {
        f"{VOTER_ID_PREFIX}{str(i).zfill(4)}"
        for i in range(VOTER_ID_START, VOTER_ID_END + 1)
    }

VALID_VOTER_IDS = generate_voter_ids()

# -------------------------
# ELECTION CONFIGURATION
# -------------------------
CONSTITUENCIES = [
    {"id": "CONST001", "name": "Bangalore North"},
    {"id": "CONST002", "name": "Bangalore South"},
    {"id": "CONST003", "name": "Mysore"},
    {"id": "CONST004", "name": "Hubli"},
    {"id": "CONST005", "name": "Mangalore"},
]

PARTIES = [
    {"id": "BJP", "name": "Bharatiya Janata Party"},
    {"id": "INC", "name": "Indian National Congress"},
]

# Candidates organized by constituency and party
CANDIDATES = {
    "CONST001": {  # Bangalore North
        "BJP": {"id": "BJP001", "name": "Ajay"},
        "INC": {"id": "INC001", "name": "Rahul Sharma"},
    },
    "CONST002": {  # Bangalore South
        "BJP": {"id": "BJP002", "name": "Narendra Babu"},
        "INC": {"id": "INC002", "name": "Manoj Desai"},
    },
    "CONST003": {  # Mysore
        "BJP": {"id": "BJP003", "name": "Rithvik"},
        "INC": {"id": "INC003", "name": "Arvind Rao"},
    },
    "CONST004": {  # Hubli
        "BJP": {"id": "BJP004", "name": "D.K Shiva Kumar"},
        "INC": {"id": "INC004", "name": "Prakash Nair"},
    },
    "CONST005": {  # Mangalore
        "BJP": {"id": "BJP005", "name": "Rajesh Kumar"},
        "INC": {"id": "INC005", "name": "Priya Menon"},
    },
}

# Flattened candidate list for backward compatibility
def get_all_candidates():
    """Get all candidates as a flat list"""
    candidates = []
    for constituency_id, parties in CANDIDATES.items():
        for party_id, candidate in parties.items():
            candidates.append({
                "id": candidate["id"],
                "name": candidate["name"],
                "party": party_id,
                "constituency": constituency_id
            })
    return candidates

ELECTION = {
    "name": "Karnataka State Election",
    "constituencies": CONSTITUENCIES,
    "parties": PARTIES,
    "candidates": get_all_candidates(),
    "start": None,
    "end": None
}


# ADMIN CONFIG
ADMIN_TOKEN = os.environ.get("ADMIN_TOKEN", "1234")


# FLASK SESSION CONFIG

SECRET_KEY = os.environ.get("FLASK_SECRET", "dev-secret")
PERMANENT_SESSION_LIFETIME = timedelta(hours=8)
