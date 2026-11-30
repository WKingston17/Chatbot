# TurboPech (Chatbot)

[English](README.md)

Une petite application de chat qui fait tourner un modèle GGUF en local avec llama.cpp. Le backend tient dans un seul fichier FastAPI avec streaming ; le frontend est en React avec Mantine. Pas de compte, pas de fournisseur cloud, pas de base de données.

## Ce que c'est, et le lien avec TurboChat

C'est la première version de ce qui est devenu [TurboChat](https://github.com/WKingston17/TurboChat). TurboChat fait tout ce que fait ce dépôt (le chat avec modèle local compris) et bien plus : adaptateurs de fournisseurs, recherche dans des documents, réponses citées et vérifiées. Pour un vrai usage, c'est TurboChat.

J'ai gardé ce dépôt avec un rôle plus étroit : **la version minimale**. Environ 360 lignes de backend, lisibles d'une traite, comme point de départ pour un chat local ou pour comprendre comment brancher llama-cpp-python sur une interface web en streaming. Il contient aussi des notes pour déployer le backend sur un GPU loué (Paperspace Gradient), ce que TurboChat n'a pas.

Il est né comme un chat d'aide scolaire. La consigne système est maintenant neutre et se règle avec la variable `SYSTEM_PROMPT`.

## Pile technique

Python 3.10+, FastAPI, sse-starlette, llama-cpp-python. React 18, Vite 7, Mantine.

## Lancer

Il faut un fichier de modèle GGUF, par exemple un Llama 3.1 8B Instruct quantifié. `backend/download_models.sh` liste des URL de téléchargement ; vérifier qu'elles sont encore valides avant de l'utiliser.

```bash
make setup           # venv, dépendances de l'API, npm ci
make setup-llama     # llama-cpp-python (compile du C++ si aucune roue ne convient)
cp backend/.env.example backend/.env    # puis renseigner MODEL_PATH
make backend         # http://127.0.0.1:8000
make frontend        # http://localhost:3000
```

Sans modèle, l'API démarre quand même et répond 503 sur `/chat` ; l'interface affiche « Modèle non chargé ». `start_app.sh` enchaîne les mêmes étapes dans un script.

Variables utiles (voir `backend/.env.example`) : `MODEL_PATH`, `MODEL_DIR`, `GPU_LAYERS`, `CORS_ORIGINS`, `SYSTEM_PROMPT`.

## Tests

```bash
make test
```

14 tests de l'API (réponse, streaming, statistiques, validation, CORS, changement de modèle). Ils utilisent un faux modèle : ils ne disent rien de llama.cpp lui-même ni de la qualité des réponses. Rien n'a été lancé avec un vrai modèle GGUF pendant cet audit, faute de fichier de modèle.

La CI (`.github/workflows/ci.yml`) lance les tests, compile le frontend et exécute `npm audit`.

## Architecture

```mermaid
flowchart LR
    B[Navigateur<br/>React + Mantine] -->|/api/chat| A[FastAPI]
    A --> L[llama-cpp-python]
    L --> M[(fichier GGUF)]
    B --> LS[(localStorage<br/>conversations)]
```

Endpoints et détails : `docs/ARCHITECTURE.md` (en anglais).

## Déploiement sur un GPU loué

`backend/GRADIENT_DEPLOYMENT.md` décrit une installation sur Paperspace Gradient. Pour un frontend de production, copier `frontend/.env.production.example` vers `frontend/.env.production`, renseigner l'URL du backend et lancer `frontend/build_for_production.sh`. Côté backend, mettre `CORS_ORIGINS` à l'adresse du frontend. Le Dockerfile et les scripts Gradient ont été mis à jour mais pas exécutés.

## Limites

- Pas d'authentification ni de limitation de débit : rester en boucle locale ou derrière un proxy. Voir `docs/SECURITY_AUDIT.md` (en anglais).
- Un seul modèle à la fois, une seule génération à la fois en pratique.
- Les conversations restent dans le navigateur.
- `MODIFICATIONS.md` est le journal d'origine de la première version, gardé tel quel.

## Licence

Aucun fichier de licence n'était présent dans ce dépôt ; tous droits réservés jusqu'à ce que j'en ajoute un.
