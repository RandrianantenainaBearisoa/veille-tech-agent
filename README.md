# Veille Tech Agent

Agent automatisé de veille technologique. Il récupère des actualités depuis des flux RSS, sélectionne les sujets les plus pertinents, détecte les doublons, rédige des résumés en français et prépare une publication visuelle sur LinkedIn.

## Fonctionnement

1. Les flux RSS sont lus depuis `config/sources_config.yaml`.
2. LangGraph orchestre les étapes de sélection, de déduplication et de synthèse.
3. Google Gemini classe les articles, évite les sujets déjà publiés et génère les contenus structurés.
4. Les informations sont enregistrées dans PostgreSQL/Supabase.
5. Les visuels sont générés avec Pillow puis envoyés dans un bucket S3 compatible Supabase.
6. Une publication validée peut être transformée en PDF et publiée sur LinkedIn.
7. Une notification Firebase peut informer l'administrateur du succès ou de l'échec.

## Fonctionnalités

- Agrégation de flux RSS par thème : IA, cybersécurité, logiciel, développement web, DevOps et IoT.
- Sélection automatique des sujets les plus utiles aux développeurs.
- Déduplication sémantique avec l'historique des publications.
- Synthèse en français avec titre, sous-titre, contenu et catégories.
- Génération d'images techniques avec badges et décorations.
- Création d'un PDF de publication.
- Publication automatique sur LinkedIn via l'API LinkedIn.
- Stockage PostgreSQL avec RLS pour les données Supabase.
- Notifications Firebase Cloud Messaging.
- Exécution automatisable avec GitHub Actions.

## Technologies

- Python 3.14+
- LangChain / LangGraph
- Google Gemini
- PostgreSQL / SQLModel
- Supabase Storage compatible S3
- LinkedIn REST API
- Firebase Admin
- Pillow / CairoSVG
- Feedparser via Trafilatura et les librairies RSS
- UV pour la gestion de l'environnement et des dépendances
- Pytest pour les tests

## Structure du projet

```text
config/                  Configuration des flux RSS
src/agent/               Graphe LangGraph et nœuds de traitement
src/ai_model/            Configuration des modèles Gemini
src/data/                Extraction et ingestion des flux
src/database/            PostgreSQL, modèles SQLModel et stockage S3
src/logging/             Configuration des logs
src/notification/        Notifications Firebase
src/publish/             Visuels, PDF et publication LinkedIn
src/utils/               Utilitaires
tests/                   Tests unitaires
run_content_creator_agent.py
run_content_publisher.py
db_init.py
ingest_needed_data.py
```

## Prérequis

- Python 3.14 ou plus récent
- UV
- Une base PostgreSQL, idéalement Supabase
- Un bucket S3 compatible Supabase
- Une clé API Google Gemini
- Une application et un compte Firebase
- Un compte LinkedIn avec les autorisations API nécessaires

## Installation

1. Cloner le projet :

```bash
git clone https://github.com/RandrianantenainaBearisoa/veille-tech-agent.git
cd veille-tech-agent
```

2. Installer les dépendances :

```bash
uv sync --frozen
```

3. Copier le fichier d'exemple des variables d'environnement :

```bash
cp .env.example .env
```

4. Renseigner les secrets dans `.env`.

## Configuration

### Variables d'environnement

| Variable | Description |
|---|---|
| `GEMINI_API_KEY` | Clé API Google Gemini |
| `DB_USERNAME` | Utilisateur PostgreSQL |
| `DB_PASSWORD` | Mot de passe PostgreSQL |
| `DB_SERVICE` | Hôte PostgreSQL ou Supabase |
| `DB_PORT` | Port PostgreSQL |
| `DB_NAME` | Nom de la base de données |
| `DB_AUTH_UID` | UID utilisé pour les politiques RLS |
| `SUPABASE_S3_ENDPOINT` | Endpoint S3 du bucket |
| `SUPABASE_S3_REGION` | Région du bucket |
| `SUPABASE_S3_ACCESS_KEY_ID` | Clé d'accès S3 |
| `SUPABASE_S3_SECRET_KEY` | Clé secrète S3 |
| `SUPABASE_S3_BUCKET_NAME` | Nom du bucket |
| `LINKEDIN_API_BASE` | URL de base de l'API LinkedIn |
| `LINKEDIN_VERSION` | Version LinkedIn API |
| `LINKEDIN_TOKEN` | Jeton d'accès LinkedIn |
| `LINKEDIN_AUTHOR_URN` | URN de l'auteur LinkedIn |
| `FIREBASE_SERVICE_ACCOUNT_JSON` | JSON complet du compte de service Firebase |
| `LANGSMITH_TRACING` | Active ou désactive le tracing LangSmith |
| `LANGSMITH_ENDPOINT` | Endpoint LangSmith |
| `LANGSMITH_API_KEY` | Clé API LangSmith |
| `LANGSMITH_AGENT_ID` | Identifiant optionnel de l'agent |
| `LANGSMITH_AGENT_ENVIRONMENT` | Environnement LangSmith |

Ne stockez jamais les secrets dans le dépôt Git. Utilisez `.env` en local et les GitHub Secrets en automatisation.

### Sources RSS

Les sources sont configurées dans `config/sources_config.yaml`.

Chaque entrée contient :

- un thème technique ;
- une liste d'URL RSS ;
- un libellé français ;
- une couleur utilisée sur les visuels.

Pour ajouter une source, ajoutez son URL à la liste correspondante puis lancez de nouveau l'ingestion des données.

## Initialisation

Initialiser les tables et les politiques RLS :

```bash
uv run python db_init.py
```

Importer les catégories et les flux configurés dans la base :

```bash
uv run python ingest_needed_data.py
```

La valeur `re_create=True` dans `db_init.py` supprime les tables existantes. Elle doit rester désactivée en production.

## Utilisation

### Générer une nouvelle sélection de contenu

```bash
uv run python run_content_creator_agent.py
```

Cette commande extrait les flux, priorise les articles, vérifie les doublons, synthétise le contenu et génère les visuels.

### Publier une publication existante

```bash
uv run python run_content_publisher.py <PUBLICATION_ID>
```

Exemple :

```bash
uv run python run_content_publisher.py 42
```

L'ID correspond à une publication créée en base de données. Le script récupère ses posts validés, génère le PDF, publie le document sur LinkedIn et ajoute les sources en commentaire.

## Tests

Lancer tous les tests :

```bash
uv run pytest
```

Lancer un dossier précis :

```bash
uv run pytest tests/agent
uv run pytest tests/publish
```

## Automatisation GitHub Actions

Le dépôt contient deux workflows manuels :

- `Run content Creator Agent` : lance la création de contenu.
- `Run content Publisher` : demande un `publication_id`, puis lance la publication LinkedIn.

Configurez les variables listées ci-dessus dans les GitHub Secrets avant d'exécuter les workflows.

## Données produites

Les principales entités enregistrées sont :

- `Feed` : source RSS.
- `Category` : catégorie technique.
- `Post` : article synthétisé.
- `Publication` : ensemble de posts prêts ou publiés.
- `AdminDevice` : appareil destiné aux notifications Firebase.

## Sécurité

- Faites tourner régulièrement les jetons LinkedIn et les clés API.
- Ne committez pas `.env`, les comptes de service Firebase, les jetons ou les identifiants.
- Vérifiez les permissions RLS Supabase avant toute exposition publique.
- Évitez d'utiliser `re_create=True` sur une base contenant des données réelles.

## Licence

Ce projet est distribué sous licence MIT. Consultez le fichier `LICENSE` pour plus d'informations.
