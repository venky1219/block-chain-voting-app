# models.py
import json
import hashlib
import time
from datetime import datetime
from typing import List, Dict, Any

def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

class VoteTransaction:
    def __init__(self, voter_token_hashed: str, candidate_id: str, constituency_id: str = None, party_id: str = None, timestamp: float = None):
        self.voter_token_hashed = voter_token_hashed  # anonymized token
        self.candidate_id = candidate_id
        self.constituency_id = constituency_id
        self.party_id = party_id
        self.timestamp = timestamp if timestamp is not None else time.time()
        self.tx_hash = self.compute_hash()

    def to_dict(self) -> Dict[str, Any]:
        result = {
            "voter_token_hashed": self.voter_token_hashed,
            "candidate_id": self.candidate_id,
            "timestamp": self.timestamp,
            "tx_hash": self.tx_hash
        }
        # Add optional fields if they exist
        if self.constituency_id:
            result["constituency_id"] = self.constituency_id
        if self.party_id:
            result["party_id"] = self.party_id
        return result

    def compute_hash(self):
        # Include all fields in hash for integrity
        payload = f"{self.voter_token_hashed}|{self.candidate_id}|{self.constituency_id or ''}|{self.party_id or ''}|{self.timestamp}"
        return sha256_hex(payload)


class Block:
    def __init__(self, index: int, prev_hash: str, transactions: List[Dict[str, Any]], timestamp: float = None):
        self.index = index
        self.prev_hash = prev_hash
        self.transactions = transactions  # list of tx dicts
        self.timestamp = timestamp if timestamp is not None else time.time()
        self.hash = self.compute_hash()

    def to_dict(self):
        return {
            "index": self.index,
            "prev_hash": self.prev_hash,
            "transactions": self.transactions,
            "timestamp": self.timestamp,
            "hash": self.hash
        }

    def compute_hash(self):
        tx_json = json.dumps(self.transactions, sort_keys=True)
        payload = f"{self.index}|{self.prev_hash}|{self.timestamp}|{tx_json}"
        return sha256_hex(payload)


class Blockchain:
    def __init__(self, chain: List[Dict] = None):
        if chain:
            # if a chain (list of dicts) is provided, use it directly
            self.chain = chain
        else:
            self.chain = []
            self.create_genesis_block()

    def create_genesis_block(self):
        genesis = Block(index=0, prev_hash="0", transactions=[], timestamp=time.time())
        self.chain = [genesis.to_dict()]

    def last_block(self):
        return self.chain[-1]

    def add_block(self, block: Block):
        self.chain.append(block.to_dict())

    def add_transactions_as_block(self, tx_dicts: List[Dict]):
        last = self.last_block()
        new_index = last["index"] + 1
        prev_hash = last["hash"]
        new_block = Block(index=new_index, prev_hash=prev_hash, transactions=tx_dicts, timestamp=time.time())
        self.add_block(new_block)
        return new_block.to_dict()

    def to_dict(self):
        return self.chain

    @staticmethod
    def is_chain_valid(chain: List[Dict]) -> bool:
        if not chain:
            return False
        # Validate genesis block and subsequent blocks
        for i in range(1, len(chain)):
            curr = chain[i]
            prev = chain[i - 1]
            # Recompute hash
            recomputed = sha256_hex(f"{curr['index']}|{curr['prev_hash']}|{curr['timestamp']}|{json.dumps(curr['transactions'], sort_keys=True)}")
            if recomputed != curr["hash"]:
                return False
            if curr["prev_hash"] != prev["hash"]:
                return False
        return True
