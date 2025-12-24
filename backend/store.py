# store.py
import json
import os
from typing import List, Dict, Any
from config import CHAIN_FILE, VOTES_FILE, DATA_DIR
from models import Blockchain

def load_chain() -> List[Dict[str, Any]]:
    if not os.path.exists(CHAIN_FILE):
        bc = Blockchain()
        save_chain(bc.to_dict())
        return bc.to_dict()
    with open(CHAIN_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            bc = Blockchain()
            save_chain(bc.to_dict())
            return bc.to_dict()

def save_chain(chain: List[Dict[str, Any]]) -> None:
    with open(CHAIN_FILE, "w", encoding="utf-8") as f:
        json.dump(chain, f, indent=2)

def append_votes_to_file(votes: List[Dict[str, Any]]):
    # optional: store raw txs
    arr = []
    if os.path.exists(VOTES_FILE):
        try:
            with open(VOTES_FILE, "r", encoding="utf-8") as f:
                arr = json.load(f)
        except:
            arr = []
    arr.extend(votes)
    with open(VOTES_FILE, "w", encoding="utf-8") as f:
        json.dump(arr, f, indent=2)
