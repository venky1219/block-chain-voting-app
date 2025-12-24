# app.py
from flask import Flask, request, jsonify, render_template, redirect, url_for, session
import services
import config
from datetime import timedelta, datetime

app = Flask(__name__)
app.secret_key = config.SECRET_KEY
app.permanent_session_lifetime = timedelta(hours=8)

# -------------------------------------------------
# Helper: format timestamp (IST)
# -------------------------------------------------
def format_timestamp(ts):
    if ts is None:
        return "N/A"
    try:
        dt = datetime.utcfromtimestamp(ts) + timedelta(hours=5, minutes=30)
        return dt.strftime("%Y-%m-%d %H:%M:%S IST")
    except:
        return "Invalid"

app.jinja_env.filters["format_timestamp"] = format_timestamp

# -------------------------------------------------
# HOME (VOTING PAGE)
# -------------------------------------------------
@app.route("/")
def home():
    return render_template(
        "vote.html",
        election=config.ELECTION,
        constituencies=config.CONSTITUENCIES,
        parties=config.PARTIES
    )

# -------------------------------------------------
# API: GET CANDIDATES
# -------------------------------------------------
@app.route("/api/candidates", methods=["GET"])
def api_candidates():
    constituency_id = request.args.get("constituency")
    party_id = request.args.get("party")

    if not constituency_id or not party_id:
        return jsonify({"candidates": []})

    candidates = config.CANDIDATES.get(constituency_id, {}).get(party_id)
    if candidates:
        return jsonify({"candidates": [candidates]})

    return jsonify({"candidates": []})

# -------------------------------------------------
# CAST VOTE (FORM)
# -------------------------------------------------
@app.route("/vote", methods=["POST"])
def vote():
    voter_id = request.form.get("voter_id")
    constituency_id = request.form.get("constituency")
    party_id = request.form.get("party")
    candidate_id = request.form.get("candidate")

    if not voter_id or not constituency_id or not party_id or not candidate_id:
        return render_template(
            "vote.html",
            election=config.ELECTION,
            constituencies=config.CONSTITUENCIES,
            parties=config.PARTIES,
            error="Please fill all fields."
        )

    # Validate voter ID format
    if not (voter_id.startswith(config.VOTER_ID_PREFIX) and len(voter_id) == 7):
        return render_template(
            "vote.html",
            election=config.ELECTION,
            constituencies=config.CONSTITUENCIES,
            parties=config.PARTIES,
            error=f"Invalid Voter ID format. Use {config.VOTER_ID_PREFIX}0001 format."
        )

    # Validate candidate belongs to party & constituency
    party_candidate = config.CANDIDATES.get(constituency_id, {}).get(party_id)
    if not party_candidate or party_candidate["id"] != candidate_id:
        return render_template(
            "vote.html",
            election=config.ELECTION,
            constituencies=config.CONSTITUENCIES,
            parties=config.PARTIES,
            error="Invalid candidate selection."
        )

    try:
        services.cast_vote(voter_id, candidate_id, constituency_id, party_id)
        return render_template("success.html")

    except ValueError:
        return render_template(
            "vote.html",
            election=config.ELECTION,
            constituencies=config.CONSTITUENCIES,
            parties=config.PARTIES,
            warning="⚠️ You have already cast your vote. Multiple voting is not allowed."
        )

# -------------------------------------------------
# API: CHAIN & VALIDATION
# -------------------------------------------------
@app.route("/api/chain")
def api_chain():
    return jsonify({"chain": services.get_chain()})

@app.route("/api/validate")
def api_validate():
    return jsonify(services.validate_chain())

# -------------------------------------------------
# ADMIN DASHBOARD
# -------------------------------------------------
@app.route("/admin", methods=["GET", "POST"])
def admin():

    # LOGOUT
    if request.args.get("logout") == "true":
        session.clear()
        return redirect("/")

    # LOGIN
    if request.method == "POST":
        token = request.form.get("admin_token")
        if token == config.ADMIN_TOKEN:
            session["is_admin"] = True
            return redirect(url_for("admin"))
        return render_template("admin.html", logged_in=False, error="Invalid admin token")

    # NOT LOGGED IN
    if not session.get("is_admin"):
        return render_template("admin.html", logged_in=False)

    # ADMIN DATA
    chain = services.get_chain()
    valid = services.validate_chain()["valid"]
    tally_data = services.tally_votes()
    peak = services.stats_peak_voting_hour()
    popular_stats = services.stats_most_popular_candidates()

    results = []
    for c in config.ELECTION["candidates"]:
        cid = c["id"]
        data = tally_data.get(cid, {"votes": 0, "first_vote_time": None, "last_vote_time": None})
        results.append({
            "id": cid,
            "name": c["name"],
            "votes": data["votes"],
            "first_vote_time": data["first_vote_time"],
            "last_vote_time": data["last_vote_time"],
            "first_vote_formatted": format_timestamp(data["first_vote_time"]),
            "last_vote_formatted": format_timestamp(data["last_vote_time"])
        })

    results.sort(key=lambda x: x["votes"], reverse=True)

    most_popular_name = None
    if popular_stats["top_candidate"]:
        for c in config.ELECTION["candidates"]:
            if c["id"] == popular_stats["top_candidate"]:
                most_popular_name = c["name"]
                break

    # 🔥 READ & CLEAR TAMPER INFO
    tamper_info = session.pop("tamper_info", None)

    return render_template(
        "admin.html",
        logged_in=True,
        chain=chain,
        valid=valid,
        results=results,
        peak=peak,
        most_popular=popular_stats,
        most_popular_name=most_popular_name,
        tamper_info=tamper_info
    )

# -------------------------------------------------
# ADMIN RESET
# -------------------------------------------------
@app.route("/admin/reset", methods=["POST"])
def admin_reset():
    if not session.get("is_admin"):
        return "Unauthorized", 403

    services.reset_blockchain()
    return redirect(url_for("admin"))

# -------------------------------------------------
# ADMIN TAMPER SIMULATION
# -------------------------------------------------
@app.route("/admin/tamper", methods=["POST"])
def admin_tamper():
    if not session.get("is_admin"):
        return "Unauthorized", 403

    result = services.simulate_tamper()
    session["tamper_info"] = result
    return redirect(url_for("admin"))

# -------------------------------------------------
# RUN APP
# -------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True, port=5000)
