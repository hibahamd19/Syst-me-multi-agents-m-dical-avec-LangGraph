# 🏥 Système Multi-Agents Médical avec LangGraph

![Python](https://img.shields.io/badge/Python-3.13-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green)
![LangGraph](https://img.shields.io/badge/LangGraph-Multi--Agents-purple)
![Streamlit](https://img.shields.io/badge/Streamlit-Frontend-red)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o-orange)
![Status](https://img.shields.io/badge/Status-Completed-success)

Un système intelligent d’orientation clinique utilisant **LangGraph**, **LangChain**, **FastAPI**, **MCP** et **OpenAI GPT-4o-mini** pour simuler un workflow médical multi-agents avec architecture **Supervisor-Worker**.

---

# 📌 Présentation

Ce projet implémente une architecture multi-agents médicale capable de :

- Poser des questions dynamiques au patient  
- Générer une synthèse clinique intelligente  
- Demander une validation humaine (médecin)  
- Générer automatiquement un rapport PDF  
- Superviser le workflow avec LangGraph  
- Utiliser MCP pour enrichir les recommandations médicales  

---

# 🖼️ Aperçu de l’Application

## 🧾 Nouvelle consultation

![Nouvelle Consultation](./docs/images/nouvelle_consultation.png)

---

## ❓ Questions dynamiques du patient

![Questions](./docs/images/questions.png)

---

## 👨‍⚕️ Validation médecin (Human-in-the-loop)

![Validation Médecin](./docs/images/validation_medecin.png)

---

## 📄 Rapport médical final

![Rapport Final](./docs/images/rapport_medical_final.png)

---

# 🏗️ Architecture du Système

```mermaid
graph TD

A[Frontend Streamlit] --> B[FastAPI Backend]

B --> C[Supervisor]

C --> D[Diagnostic Agent]
C --> E[Physician Review]
C --> F[Report Agent]

D --> G[MCP Server]

F --> H[PDF Generator]
F --> I[Consultation History]

C --> J[LangSmith Tracing]
```

---

# 🔄 Workflow Multi-Agents

```text
                ┌──────────────────┐
                │    Supervisor    │
                └────────┬─────────┘
                         │
        ┌────────────────┼────────────────┐
        │                │                │
        ▼                ▼                ▼

┌─────────────┐ ┌────────────────┐ ┌──────────────┐
│ Diagnostic  │ │ PhysicianReview│ │ Report Agent │
│    Agent    │ │ Human-in-Loop  │ │ PDF + History│
└─────────────┘ └────────────────┘ └──────────────┘
```

---

# 🤖 Fonctionnalités Principales

## ✅ Orchestration Supervisor-Worker

Le Supervisor contrôle dynamiquement les transitions entre les agents.

---

## ✅ Questionnaire Médical Dynamique

L’agent de diagnostic pose jusqu’à 5 questions adaptées aux symptômes.

---

## ✅ Human-in-the-Loop

Le workflow s’interrompt pour permettre la validation d’un médecin humain grâce à `interrupt()` de LangGraph.

---

## ✅ Synthèse Clinique IA

Le système génère automatiquement une analyse clinique via GPT-4o-mini.

---

## ✅ Génération PDF

Création automatique d’un rapport médical final.

---

## ✅ Intégration MCP

Utilisation d’un serveur MCP pour récupérer des informations médicales et médicaments.

---

## ✅ LangSmith Monitoring

Toutes les exécutions sont tracées dans LangSmith :

- appels LLM
- transitions
- coûts
- temps d’exécution
- debugging

---

# 🛠️ Stack Technique

| Technologie | Rôle |
|---|---|
| LangGraph | Workflow Multi-Agents |
| LangChain | Orchestration LLM |
| FastAPI | API Backend |
| Streamlit | Frontend |
| OpenAI GPT-4o-mini | Intelligence Artificielle |
| MCP | Outils Médicaux |
| ReportLab | Génération PDF |
| LangSmith | Monitoring |
| UV | Gestion dépendances |

---

# 📁 Structure du Projet

```text
projet/
│
├── backend/
│   └── app/
│       ├── api.py
│       ├── graph.py
│       ├── state.py
│       ├── llm.py
│       ├── history.py
│       ├── pdf_generator.py
│       │
│       ├── nodes/
│       │   ├── supervisor.py
│       │   ├── diagnostic_agent.py
│       │   ├── physician_review.py
│       │   └── report_agent.py
│       │
│       └── tools/
│           ├── mcp_client.py
│           ├── patient_tools.py
│           └── care_tools.py
│
├── frontend/
│   └── app.py
│
├── mcp_server/
│   └── server.py
│
├── reports/
│
├── consultation_history/
│
├── backend/tests/
│   └── test_scenarios.py
│
├── docs/
│   ├── ARCHITECTURE.md
│   └── images/
│
├── .env
├── pyproject.toml
├── langgraph.json
└── README.md
```

---

# 🚀 Installation

## 1️⃣ Cloner le Projet

```bash
git clone https://github.com/your-username/medical-multi-agent.git

cd medical-multi-agent
```

---

## 2️⃣ Installer les dépendances

```bash
uv venv

uv sync
```

---

# 🔐 Variables d’Environnement

Créer un fichier `.env`

```env
OPENAI_API_KEY=sk-...

LANGSMITH_API_KEY=lsv2_pt_...

LANGSMITH_TRACING_V2=true

LANGSMITH_PROJECT=medical-diagnostic-system

LANGSMITH_ENDPOINT=https://api.smith.langchain.com
```

---

# ▶️ Lancement de l’Application

## Terminal 1 — FastAPI Backend

```bash
uv run uvicorn backend.app.api:app --reload
```

API disponible sur :

```text
http://127.0.0.1:8000
```

---

## Terminal 2 — MCP Server

```bash
uv run uvicorn mcp_server.server:app --reload --port 9000
```

---

## Terminal 3 — LangGraph Studio

```bash
uv run langgraph dev
```

Studio disponible sur :

```text
https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024
```

---

## Terminal 4 — Frontend Streamlit

```bash
uv run streamlit run frontend/app.py
```

Interface :

```text
http://localhost:8501
```

---

# 🔄 Workflow Complet

## 1️⃣ Création Session

Le backend crée un `thread_id` unique.

---

## 2️⃣ Diagnostic Agent

- Pose les questions
- Analyse les réponses
- Génère la synthèse clinique

---

## 3️⃣ Physician Review

- Pause LangGraph avec `interrupt()`
- Validation humaine obligatoire

---

## 4️⃣ Report Agent

- Génération du rapport final
- Création PDF
- Sauvegarde historique

---

# 🔧 API Endpoints

---

## POST `/sessions/start`

Créer une nouvelle session.

### Request

```json
{
  "patient_case": "Fièvre et toux depuis 3 jours"
}
```

### Response

```json
{
  "thread_id": "uuid",
  "status": "active"
}
```

---

## POST `/consultation/start`

Démarrer la consultation.

---

## POST `/consultation/resume`

Envoyer réponse patient.

---

## POST `/consultation/physician`

Validation médecin.

---

## GET `/consultation/{thread_id}`

Récupérer état consultation.

---

## GET `/consultation/{thread_id}/report`

Récupérer rapport final.

---

## GET `/history`

Historique consultations.

---

# 🧠 Capacités IA

- Orchestration Multi-Agents
- Diagnostic conversationnel
- Mémoire via thread_id
- Human-in-the-loop
- Génération intelligente de rapports
- Tracing LangSmith
- Utilisation d’outils MCP
- Synthèse clinique automatique

---

# 📊 LangSmith Monitoring

Toutes les exécutions sont observables via LangSmith :

- appels OpenAI
- coûts
- tokens
- transitions
- debugging

Dashboard :

```text
https://smith.langchain.com
```

---

# 🧪 Tests

## Exécuter les scénarios obligatoires

```bash
uv run python backend/tests/test_scenarios.py
```

---

## Exécuter le workflow local

```bash
uv run python test_complete.py
```

---

# ✅ Conformité au Cahier des Charges

| Exigence | Statut |
|---|---|
| LangGraph | ✅ |
| Multi-Agents | ✅ |
| Supervisor | ✅ |
| FastAPI | ✅ |
| Streamlit | ✅ |
| Human Review | ✅ |
| Interrupt | ✅ |
| PDF | ✅ |
| MCP | ✅ |
| LangSmith | ✅ |
| Tests | ✅ |
| Historique | ✅ |

---

# ⚠️ Limitations

- Ce système ne remplace pas un médecin réel
- Les diagnostics sont des orientations cliniques
- Validation humaine obligatoire
- Les données ne sont pas stockées dans une base sécurisée

---

# 🚀 Améliorations Futures

- Authentification JWT
- PostgreSQL
- Docker & Kubernetes
- RAG médical
- Voice AI
- Dashboard analytics
- Support multimodal
- Déploiement cloud

---

# 👨‍💻 Auteur

Projet réalisé dans le cadre du module :

### Diagnostic Médical Multi-Agents avec LangGraph

Encadré par :

**Pr. Mohamed YOUSSFI**

---

# 📜 Licence

Projet académique et éducatif.

---

# ⭐ Statut Final

## ✅ Projet COMPLET et conforme au cahier des charges

- Supervisor réel
- Workflow LangGraph
- Human-in-the-loop
- Multi-agents
- FastAPI
- Streamlit
- MCP
- LangSmith
- PDF
- Tests
- Historique

✨ Architecture moderne orientée IA Agentique.