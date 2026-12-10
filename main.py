from flask import Flask, request, jsonify, render_template
from kairos_scraper import (login_kairos, get_notes, get_planning, get_absences, parse_notes_html,
                            format_planning, get_annees_scolaires, trouver_annee_scolaire)
from docs_content import ROUTES, ROUTES_PAR_ID

app = Flask(__name__)


# ---------- Pages de documentation (GET) ----------

def public_base_url():
    """Adresse publique de l'API. Render sert en HTTPS derrière un proxy, donc on force https hors local."""
    url = request.host_url.rstrip("/")
    if url.startswith("http://") and not request.host.startswith(("localhost", "127.0.0.1")):
        url = "https://" + url[len("http://"):]
    return url


def render_docs(route_id=None):
    routes = ROUTES if route_id is None else [ROUTES_PAR_ID[route_id]]
    return render_template(
        "docs.html",
        routes=routes,
        single=route_id is not None,
        base_url=public_base_url(),
    )


@app.route("/")
def home():
    return render_docs()


@app.get("/notes")
def notes_doc():
    return render_docs("notes")


@app.get("/planning")
def planning_doc():
    return render_docs("planning")


@app.get("/absences")
def absences_doc():
    return render_docs("absences")


@app.get("/annees")
def annees_doc():
    return render_docs("annees")


# ---------- Routes de l'API (POST) ----------

@app.route("/notes", methods=["POST"])
def notes():
    data = request.json
    session = login_kairos(data["j_username"], data["j_password"])
    if not session:
        return jsonify({"error": "Identifiants invalides"}), 401

    # anneeScolaireId : id Kairos exact, utilisé tel quel.
    # annee : filtre lisible ("2025-2026" ou "2025"), converti en id grâce à la liste lue sur Kairos.
    # Aucun des deux : l'année en cours sur Kairos.
    annee_id = data.get("anneeScolaireId")
    if annee_id is None:
        annees = get_annees_scolaires(session)
        annee_id = trouver_annee_scolaire(annees, data.get("annee"))
        if annee_id is None:
            if not annees:
                return jsonify({"error": "Impossible de lire la liste des années sur Kairos. "
                                         "Envoie directement anneeScolaireId."}), 400
            return jsonify({
                "error": "Année scolaire introuvable",
                "annees_disponibles": [a["libelle"] for a in annees]
            }), 400

    notes_html = get_notes(session, annee_id)
    notes_data = parse_notes_html(notes_html)
    return jsonify({"anneeScolaireId": str(annee_id), "notes": notes_data})


@app.route("/annees", methods=["POST"])
def annees():
    data = request.json
    session = login_kairos(data["j_username"], data["j_password"])
    if not session:
        return jsonify({"error": "Identifiants invalides"}), 401
    return jsonify({"annees": get_annees_scolaires(session)})


@app.route("/planning", methods=["POST"])
def planning():
    data = request.json
    session = login_kairos(data["j_username"], data["j_password"])
    if not session:
        return jsonify({"error": "Identifiants invalides"}), 401
    start = data.get("start")
    end = data.get("end")
    classe_id = data.get("classeId")
    planning_data = get_planning(session, start, end, classe_id)
    formatted = format_planning(planning_data)
    return jsonify(formatted)


@app.route("/absences", methods=["POST"])
def absences():
    data = request.json
    session = login_kairos(data["j_username"], data["j_password"])
    if not session:
        return jsonify({"error": "Identifiants invalides"}), 401
    absences_data = get_absences(session)
    return jsonify({"absences": absences_data})


if __name__ == "__main__":
    from waitress import serve
    serve(app, host="0.0.0.0", port=10000)
