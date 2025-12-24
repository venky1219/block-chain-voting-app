# services.py
import hashlib
import time
from collections import defaultdict

import config
from models import VoteTransaction, Blockchain
from store import load_chain, save_chain, append_votes_to_file


# -------------------------------------------------
# Utility: anonymize voter token
# -------------------------------------------------
def anonymize_token(token: str) -> str:
    """
    Hash voter token with a salt to anonymize it
    """
    raw = f"{config.TOKEN_SALT}|{token}"
    return hashlib.sha256(raw.encode()).hexdigest()


# -------------------------------------------------
# Utility: check if voter already voted
# -------------------------------------------------
def has_already_voted(voter_hash: str) -> bool:
    """
    Ensures one voter can vote only once
    """
    chain = load_chain()
    for block in chain[1:]:  # skip genesis block
        for tx in block.get("transactions", []):
            if tx.get("voter_token_hashed") == voter_hash:
                return True
    return False


# -------------------------------------------------
# CORE: cast vote (block creation)
# -------------------------------------------------
def cast_vote(voter_id: str, candidate_id: str, constituency_id: str = None, party_id: str = None):
    """
    Cast a vote, create a transaction, add block to blockchain
    Args:
        voter_id: Voter identification number
        candidate_id: ID of the selected candidate
        constituency_id: ID of the constituency (optional)
        party_id: ID of the party (optional)
    """
    voter_hash = anonymize_token(voter_id)

    # 🚫 Prevent double voting
    if has_already_voted(voter_hash):
        raise ValueError(" voter has already voted")

    # Create vote transaction
    tx = VoteTransaction(
        voter_token_hashed=voter_hash,
        candidate_id=candidate_id,
        constituency_id=constituency_id,
        party_id=party_id,
        timestamp=time.time()
    )

    # Load blockchain and append block
    chain = load_chain()
    blockchain = Blockchain(chain=chain)
    new_block = blockchain.add_transactions_as_block([tx.to_dict()])

    # Persist blockchain & transaction log
    save_chain(blockchain.to_dict())
    append_votes_to_file([tx.to_dict()])

    return new_block


# -------------------------------------------------
# READ: get full blockchain
# -------------------------------------------------
def get_chain():
    """
    Return the full blockchain
    """
    return load_chain()


# -------------------------------------------------
# VALIDATION: check blockchain integrity
# -------------------------------------------------
def validate_chain():
    """
    Validate blockchain hashes and links
    """
    chain = load_chain()
    is_valid = Blockchain.is_chain_valid(chain)
    return {
        "valid": is_valid,
        "length": len(chain)
    }


# -------------------------------------------------
# RESULTS: tally votes per candidate with timestamps
# -------------------------------------------------
def tally_votes():
    """
    Count votes per candidate and collect timestamp information
    Returns dict with candidate_id -> {
        'votes': count,
        'first_vote_time': timestamp,
        'last_vote_time': timestamp
    }
    """
    counts = defaultdict(int)
    first_votes = {}  # candidate_id -> first timestamp
    last_votes = {}   # candidate_id -> last timestamp
    chain = load_chain()

    for block in chain[1:]:  # skip genesis
        for tx in block.get("transactions", []):
            candidate = tx.get("candidate_id")
            timestamp = tx.get("timestamp")
            if candidate:
                counts[candidate] += 1
                # Track first and last vote timestamps
                if candidate not in first_votes or (timestamp and timestamp < first_votes[candidate]):
                    first_votes[candidate] = timestamp
                if candidate not in last_votes or (timestamp and timestamp > last_votes[candidate]):
                    last_votes[candidate] = timestamp

    # Build result dictionary
    result = {}
    for candidate_id, vote_count in counts.items():
        result[candidate_id] = {
            'votes': vote_count,
            'first_vote_time': first_votes.get(candidate_id),
            'last_vote_time': last_votes.get(candidate_id)
        }
    
    return result


# -------------------------------------------------
# ANALYTICS: peak voting hour
# -------------------------------------------------
def stats_peak_voting_hour():
    """
    Find the hour (UTC) with maximum votes
    """
    hour_counts = defaultdict(int)
    chain = load_chain()

    for block in chain[1:]:
        for tx in block.get("transactions", []):
            ts = tx.get("timestamp")
            if ts:
                hour = time.gmtime(ts).tm_hour
                hour_counts[hour] += 1

    if not hour_counts:
        return {"peak_hour": None, "peak_count": 0}

    peak_hour = max(hour_counts, key=hour_counts.get)
    return {
        "peak_hour": peak_hour,
        "peak_count": hour_counts[peak_hour]
    }

# -------------------------------------------------
# ANALYTICS: most popular candidate(s)
# -------------------------------------------------
def stats_most_popular_candidates():
    """
    Find the most popular candidate(s) by vote count
    Returns dict with top candidate info and list of all candidates sorted by votes
    """
    tally = tally_votes()
    
    if not tally:
        return {
            "top_candidate": None,
            "top_votes": 0,
            "top_candidates": []  # in case of ties
        }
    
    # Find maximum vote count
    max_votes = max(info['votes'] for info in tally.values())
    
    # Find all candidates with max votes (handle ties)
    top_candidates = [
        candidate_id for candidate_id, info in tally.items()
        if info['votes'] == max_votes
    ]
    
    # Get top candidate ID (first one if multiple)
    top_candidate_id = top_candidates[0] if top_candidates else None
    
    return {
        "top_candidate": top_candidate_id,
        "top_votes": max_votes,
        "top_candidates": top_candidates  # all candidates with max votes
    }

def reset_blockchain():
    """
    Clears all votes and resets blockchain to genesis block
    (ADMIN ONLY operation)
    """
    from models import Blockchain
    from store import save_chain

    bc = Blockchain()  # creates new genesis block
    save_chain(bc.to_dict())



def simulate_tamper():
    """
    Simulates blockchain tampering and
    records before/after hash for demo.
    """
    from datetime import datetime, timedelta

    chain = load_chain()

    for block in chain[1:]:  # skip genesis
        txs = block.get("transactions", [])
        if txs:
            before_hash = block["hash"]

            # 🔥 Tamper transaction
            txs[0]["candidate_id"] = "TAMPERED_PARTY"

            # Do NOT recompute hash (intentional)
            after_hash = block["hash"]

            # Log tamper event
            log_tamper_event(
                block_index=block["index"],
                before_hash=before_hash,
                after_hash=after_hash
            )

            save_chain(chain)

            return {
                "block_index": block["index"],
                "before_hash": before_hash,
                "after_hash": after_hash
            }

    return None

def log_tamper_event(block_index, before_hash, after_hash):
    """
    Log tamper attempts with IST timestamp
    """
    import json, os, datetime

    log_file = os.path.join(config.DATA_DIR, "tamper_log.json")

    ist_time = datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)

    entry = {
        "block_index": block_index,
        "before_hash": before_hash,
        "after_hash": after_hash,
        "timestamp_ist": ist_time.strftime("%Y-%m-%d %H:%M:%S IST")
    }

    logs = []
    if os.path.exists(log_file):
        try:
            with open(log_file, "r") as f:
                logs = json.load(f)
        except:
            logs = []

    logs.append(entry)

    with open(log_file, "w") as f:
        json.dump(logs, f, indent=2)


