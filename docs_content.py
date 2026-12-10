"""Contenu de la documentation affichée sur la page d'accueil et sur les routes en GET."""
import json


def _json(obj):
    return json.dumps(obj, indent=2, ensure_ascii=False)


IDENTIFIANTS = [
    {"nom": "j_username", "type": "texte", "requis": True,
     "description": "Ton identifiant Kairos BEM."},
    {"nom": "j_password", "type": "texte", "requis": True,
     "description": "Ton mot de passe Kairos BEM."},
]

ERREUR_401 = {
    "code": 401,
    "quand": "Kairos a refusé la connexion avec ces identifiants.",
    "corps": {"error": "Identifiants invalides"},
}

ERREUR_ANNEE = {
    "code": 400,
    "quand": "L'année demandée n'existe pas sur ton portail Kairos.",
    "corps": {"error": "Année scolaire introuvable",
              "annees_disponibles": ["2024-2025", "2025-2026"]},
}

ROUTES = [
    {
        "id": "notes",
        "method": "POST",
        "path": "/notes",
        "titre": "Notes",
        "resume": "Renvoie toutes tes notes d'une année scolaire : matière, type "
                  "d'évaluation, date, enseignant, semestre et note obtenue. Sans filtre, "
                  "c'est l'année en cours sur Kairos.",
        "params": IDENTIFIANTS + [
            {"nom": "annee", "type": "texte", "requis": False,
             "description": "Année voulue : « 2025-2026 » ou l'année de rentrée « 2025 »."},
            {"nom": "anneeScolaireId", "type": "texte", "requis": False,
             "description": "Identifiant Kairos exact de l'année (voir /annees). "
                            "Prioritaire sur annee."},
        ],
        "body": {"j_username": "prenom.nom", "j_password": "ton-mot-de-passe",
                 "annee": "2025-2026"},
        "response": {
            "anneeScolaireId": "104",
            "notes": [
                {
                    "matiere": "Marketing digital",
                    "type": "Examen",
                    "date": "15/10/2026",
                    "enseignant": "M. Dupont",
                    "semestre": "Semestre 1",
                    "note": 14.5,
                },
                {
                    "matiere": "Contrôle de gestion",
                    "type": "Devoir",
                    "date": "22/10/2026",
                    "enseignant": "Mme Martin",
                    "semestre": "Semestre 1",
                    "note": None,
                },
            ]
        },
        "champs": [
            ("anneeScolaireId", "Identifiant Kairos de l'année scolaire interrogée."),
            ("matiere", "Nom de la matière."),
            ("type", "Type d'évaluation (Examen, Devoir…)."),
            ("date", "Date de l'évaluation, telle qu'affichée sur Kairos."),
            ("enseignant", "Nom de l'enseignant."),
            ("semestre", "Semestre concerné."),
            ("note", "Note obtenue, ou null si elle n'est pas encore saisie."),
        ],
        "remarques": [
            "Sans annee ni anneeScolaireId, l'API prend l'année en cours proposée par Kairos.",
            "Pour voir les années disponibles et leurs identifiants, utilise /annees.",
        ],
        "erreurs": [ERREUR_401, ERREUR_ANNEE],
    },
    {
        "id": "planning",
        "method": "POST",
        "path": "/planning",
        "titre": "Emploi du temps",
        "resume": "Renvoie les cours de ta classe entre deux dates : matière, "
                  "professeur, salle, semestre, heure de début et de fin.",
        "params": IDENTIFIANTS + [
            {"nom": "start", "type": "date", "requis": True,
             "description": "Début de la période."},
            {"nom": "end", "type": "date", "requis": True,
             "description": "Fin de la période."},
            {"nom": "classeId", "type": "texte", "requis": True,
             "description": "Identifiant Kairos de ta classe."},
        ],
        "body": {
            "j_username": "prenom.nom",
            "j_password": "ton-mot-de-passe",
            "start": "2026-09-28",
            "end": "2026-10-04",
            "classeId": "1234",
        },
        "response": [
            {
                "couleur": "#3a87ad",
                "matiere": "Marketing digital",
                "professeur": "M. Dupont",
                "salle": "B204",
                "semestre": "Semestre 1",
                "debut": "2026-09-29T08:30:00",
                "fin": "2026-09-29T10:30:00",
            }
        ],
        "champs": [
            ("couleur", "Couleur du cours dans le planning Kairos."),
            ("matiere", "Nom de la matière, ou « Inconnu » si l'intitulé n'a pas pu être lu."),
            ("professeur", "Nom du professeur."),
            ("salle", "Salle du cours."),
            ("semestre", "Semestre concerné."),
            ("debut", "Début du cours (ISO 8601)."),
            ("fin", "Fin du cours (ISO 8601)."),
        ],
        "remarques": [
            "La réponse est directement une liste de cours, sans clé englobante.",
            "Pour trouver ton classeId et le format de date attendu : ouvre la page "
            "Emploi du temps sur Kairos, puis l'onglet Réseau des outils de "
            "développement, et regarde la requête getEmploisDuTemps.",
        ],
        "erreurs": [ERREUR_401],
    },
    {
        "id": "absences",
        "method": "POST",
        "path": "/absences",
        "titre": "Absences",
        "resume": "Renvoie ton relevé d'assiduité : matière, date, statut de "
                  "l'absence et professeur.",
        "params": IDENTIFIANTS,
        "body": {"j_username": "prenom.nom", "j_password": "ton-mot-de-passe"},
        "response": {
            "absences": [
                {
                    "matiere": "Contrôle de gestion",
                    "date": "07/10/2026",
                    "statut": "Non justifiée",
                    "professeur": "Mme Martin",
                }
            ]
        },
        "champs": [
            ("matiere", "Nom de la matière."),
            ("date", "Date de l'absence, telle qu'affichée sur Kairos."),
            ("statut", "Statut de l'absence indiqué par Kairos."),
            ("professeur", "Nom du professeur."),
        ],
        "remarques": [],
        "erreurs": [ERREUR_401],
    },
    {
        "id": "annees",
        "method": "POST",
        "path": "/annees",
        "titre": "Années scolaires",
        "resume": "Renvoie les années scolaires disponibles sur ton portail, avec "
                  "l'identifiant Kairos de chacune. Utile pour filtrer /notes.",
        "params": IDENTIFIANTS,
        "body": {"j_username": "prenom.nom", "j_password": "ton-mot-de-passe"},
        "response": {
            "annees": [
                {"id": "98", "libelle": "2024-2025", "selectionnee": False},
                {"id": "104", "libelle": "2025-2026", "selectionnee": True},
            ]
        },
        "champs": [
            ("id", "Identifiant Kairos, à passer dans anneeScolaireId sur /notes."),
            ("libelle", "Année telle qu'affichée sur Kairos, utilisable dans annee sur /notes."),
            ("selectionnee", "true pour l'année proposée par défaut (l'année en cours)."),
        ],
        "remarques": [
            "Une liste vide signifie que le sélecteur d'année n'a pas été trouvé sur la "
            "page Notes de Kairos.",
        ],
        "erreurs": [ERREUR_401],
    },
]

for _route in ROUTES:
    _route["body_json"] = _json(_route["body"])
    _route["response_json"] = _json(_route["response"])
    for _err in _route["erreurs"]:
        _err["corps_json"] = _json(_err["corps"])

ROUTES_PAR_ID = {r["id"]: r for r in ROUTES}
