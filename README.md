# API Kairos BEM

API non officielle qui récupère les données du portail étudiant [Kairos BEM](https://bem.kairossuite.com/kairos_bem/) et les renvoie en JSON : notes, emploi du temps et absences.

**Adresse :** https://api-kairos-bem.onrender.com

Ouvrir l'adresse dans un navigateur affiche la documentation complète. Chaque route ouverte en GET (par exemple [/notes](https://api-kairos-bem.onrender.com/notes)) affiche sa propre page de description. Pour obtenir les données, il faut envoyer une requête **POST**.

## Routes

| Méthode | Route        | Description                                        |
|---------|--------------|----------------------------------------------------|
| POST    | `/notes`     | Notes d'une année scolaire (en cours par défaut)   |
| POST    | `/planning`  | Emploi du temps de la classe entre deux dates      |
| POST    | `/absences`  | Relevé d'assiduité                                 |
| POST    | `/annees`    | Années scolaires disponibles et leurs identifiants |

Toutes les routes attendent un corps JSON contenant au minimum tes identifiants Kairos :

```json
{
  "j_username": "prenom.nom",
  "j_password": "ton-mot-de-passe"
}
```

### POST /notes

Champs facultatifs pour choisir l'année :

| Champ             | Description                                                                 |
|-------------------|-----------------------------------------------------------------------------|
| `annee`           | Année voulue : `"2025-2026"`, `"2025/2026"` ou l'année de rentrée `"2025"`  |
| `anneeScolaireId` | Identifiant Kairos exact de l'année (voir `/annees`), prioritaire sur `annee` |

Sans aucun des deux, l'API prend automatiquement l'année en cours proposée par Kairos.

```bash
# Année en cours
curl -X POST https://api-kairos-bem.onrender.com/notes \
  -H "Content-Type: application/json" \
  -d '{"j_username": "prenom.nom", "j_password": "ton-mot-de-passe"}'

# Année précise
curl -X POST https://api-kairos-bem.onrender.com/notes \
  -H "Content-Type: application/json" \
  -d '{"j_username": "prenom.nom", "j_password": "ton-mot-de-passe", "annee": "2024-2025"}'
```

Réponse :

```json
{
  "anneeScolaireId": "104",
  "notes": [
    {
      "matiere": "Marketing digital",
      "type": "Examen",
      "date": "15/10/2026",
      "enseignant": "M. Dupont",
      "semestre": "Semestre 1",
      "note": 14.5
    }
  ]
}
```

`note` vaut `null` quand la note n'est pas encore saisie. `anneeScolaireId` indique l'année réellement interrogée.

Comment l'année est choisie : l'API lit le sélecteur d'année de la page *Notes* du portail, puis cherche celle qui correspond au filtre. Si l'année demandée n'existe pas, elle répond 400 avec la liste des années disponibles.

### POST /planning

Champs supplémentaires dans le corps :

| Champ      | Description                         |
|------------|-------------------------------------|
| `start`    | Début de la période                 |
| `end`      | Fin de la période                   |
| `classeId` | Identifiant Kairos de ta classe     |

```bash
curl -X POST https://api-kairos-bem.onrender.com/planning \
  -H "Content-Type: application/json" \
  -d '{"j_username": "prenom.nom", "j_password": "ton-mot-de-passe", "start": "2026-09-28", "end": "2026-10-04", "classeId": "1234"}'
```

Réponse (une liste de cours, sans clé englobante) :

```json
[
  {
    "couleur": "#3a87ad",
    "matiere": "Marketing digital",
    "professeur": "M. Dupont",
    "salle": "B204",
    "semestre": "Semestre 1",
    "debut": "2026-09-29T08:30:00",
    "fin": "2026-09-29T10:30:00"
  }
]
```

Pour trouver ton `classeId` et le format de date attendu par Kairos : ouvre la page *Emploi du temps* du portail, puis l'onglet *Réseau* des outils de développement du navigateur, et regarde la requête `getEmploisDuTemps`.

### POST /absences

```bash
curl -X POST https://api-kairos-bem.onrender.com/absences \
  -H "Content-Type: application/json" \
  -d '{"j_username": "prenom.nom", "j_password": "ton-mot-de-passe"}'
```

Réponse :

```json
{
  "absences": [
    {
      "matiere": "Contrôle de gestion",
      "date": "07/10/2026",
      "statut": "Non justifiée",
      "professeur": "Mme Martin"
    }
  ]
}
```

### POST /annees

```bash
curl -X POST https://api-kairos-bem.onrender.com/annees \
  -H "Content-Type: application/json" \
  -d '{"j_username": "prenom.nom", "j_password": "ton-mot-de-passe"}'
```

Réponse :

```json
{
  "annees": [
    { "id": "98", "libelle": "2024-2025", "selectionnee": false },
    { "id": "104", "libelle": "2025-2026", "selectionnee": true }
  ]
}
```

`selectionnee` vaut `true` pour l'année proposée par défaut sur Kairos, c'est-à-dire l'année en cours.

### Erreurs

| Code | Cas                                         | Corps                                    |
|------|---------------------------------------------|------------------------------------------|
| 401  | Kairos refuse la connexion                  | `{"error": "Identifiants invalides"}`    |
| 400  | `/notes` : l'année demandée n'existe pas     | `{"error": "Année scolaire introuvable", "annees_disponibles": [...]}` |
| 400  | `/notes` : la liste des années est illisible et seul `annee` est fourni | `{"error": "Impossible de lire la liste des années sur Kairos. ..."}` |

### Exemple en Python

```python
import requests

r = requests.post(
    "https://api-kairos-bem.onrender.com/notes",
    json={"j_username": "prenom.nom", "j_password": "ton-mot-de-passe"},
    timeout=90,
)
print(r.json())
```

### Exemple en JavaScript

```javascript
const res = await fetch("https://api-kairos-bem.onrender.com/notes", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ j_username: "prenom.nom", j_password: "ton-mot-de-passe" }),
});
console.log(await res.json());
```

## Lancer en local

Prérequis : Python 3.10 ou plus récent.

```bash
git clone <url-du-depot>
cd <dossier-du-depot>
pip install -r requirements.txt
python main.py
```

L'API tourne alors sur http://localhost:10000.

## Déploiement sur Render

Le service est déployé sur [Render](https://render.com) (plan gratuit) avec la configuration de `render.yaml` :

- commande de démarrage : `python main.py` (serveur Waitress sur le port 10000) ;
- déploiement automatique à chaque push (`autoDeploy: true`).

Sur le plan gratuit, le service se met en veille après une période sans trafic. La première requête qui suit peut mettre jusqu'à une minute à répondre, d'où le `timeout` généreux dans les exemples.

## Structure du projet

```
.
├── main.py              # Application Flask : routes POST de l'API et pages de documentation
├── kairos_scraper.py    # Connexion à Kairos et extraction des notes, du planning et des absences
├── docs_content.py      # Contenu de la documentation affichée pour chaque route
├── templates/
│   └── docs.html        # Mise en page de la documentation
├── requirements.txt
├── runtime.txt
└── render.yaml
```

Pour modifier la documentation affichée (descriptions, exemples, remarques), il suffit d'éditer `docs_content.py`.

## Limites connues

- Si le sélecteur d'année de la page *Notes* ne peut pas être lu, `/notes` sans filtre revient à l'année `104` (`ANNEE_PAR_DEFAUT` dans `kairos_scraper.py`). Dans ce cas, passe `anneeScolaireId` directement.
- L'API lit les pages HTML du portail : si Kairos modifie sa mise en page, l'extraction peut cesser de fonctionner.

## Confidentialité

Les identifiants servent uniquement à ouvrir une session sur Kairos le temps de la requête. L'API ne les enregistre pas. Utilise-la uniquement en HTTPS.

## Avertissement

Projet personnel, non affilié à Kairos ni à BEM. Il n'accède qu'aux données visibles par l'étudiant qui fournit ses propres identifiants.
