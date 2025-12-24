# Blockchain Voting Demo (Python + Flask)

## Setup
1. Create virtualenv and install:
   cd backend
   python -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
   pip install -r requirements.txt

2. Run the app:
   python app.py

   GUI available at http://127.0.0.1:5000/

3. Admin:
   Visit /admin and use ADMIN_TOKEN (config.ADMIN_TOKEN or set env ADMIN_TOKEN)

4. Generate test votes:
   python ../scripts/generate_dummy_votes.py   # or run from backend after adjusting imports

5. Tests:
   python -m unittest discover ../tests
