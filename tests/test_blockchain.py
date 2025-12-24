# tests/test_blockchain.py
import unittest
from backend.models import VoteTransaction, Block, Blockchain
from backend.services import anonymize_token
import time

class TestBlockchain(unittest.TestCase):
    def test_vote_transaction_hash(self):
        t = anonymize_token("abc-123")
        tx = VoteTransaction(voter_token_hashed=t, candidate_id="c1")
        self.assertIsNotNone(tx.tx_hash)
        self.assertEqual(tx.tx_hash, tx.compute_hash())

    def test_block_hash_consistency(self):
        tx = {"voter_token_hashed": "x", "candidate_id": "c1", "timestamp": time.time(), "tx_hash": "h"}
        b = Block(index=1, prev_hash="0", transactions=[tx])
        self.assertEqual(b.hash, b.compute_hash())

    def test_chain_validation(self):
        bc = Blockchain()
        tx1 = {"voter_token_hashed": "a", "candidate_id": "c1", "timestamp": time.time(), "tx_hash":"t1"}
        b1 = Block(index=1, prev_hash=bc.last_block()["hash"], transactions=[tx1])
        bc.add_block(b1)
        self.assertTrue(Blockchain.is_chain_valid(bc.to_dict()))
        # corrupt block
        bc.chain[1]["transactions"][0]["candidate_id"] = "tampered"
        self.assertFalse(Blockchain.is_chain_valid(bc.to_dict()))

if __name__ == "__main__":
    unittest.main()
