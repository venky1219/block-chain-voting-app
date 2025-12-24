# scripts/generate_dummy_votes.py
# Generate random votes to populate chain for demo/testing
import random, time
from backend import services, config

def random_token(i):
    return f"voter-{i}"

def main(n=20):
    candidate_ids = [c["id"] for c in config.ELECTION["candidates"]]
    for i in range(n):
        t = random_token(i)
        c = random.choice(candidate_ids)
        services.cast_vote(t, c)
        time.sleep(0.01)
    print(f"Generated {n} votes.")

if __name__ == "__main__":
    main(30)
