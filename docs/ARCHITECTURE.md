# Architecture Technique et Justifications

## Vue d'ensemble

Ce document présente l'architecture du système multi-agents médical et justifie les choix techniques effectués pour répondre aux exigences du cahier des charges.

---

## 1. Architecture Générale

### Pattern Architectural : Supervisor-Worker avec LangGraph

**Choix :** Utilisation du pattern Supervisor-Worker orchestré par LangGraph

**Justification :**
- **Orchestration centralisée :** Le Supervisor est le point d'entrée unique et décide des transitions entre agents, ce qui permet un contrôle fin du workflow
- **Flexibilité :** LangGraph permet de modifier le workflow sans changer le code des agents individuels
- **Observabilité :** LangGraph Studio offre une visualisation claire des transitions et états intermédiaires
- **Human-in-the-Loop :** Support natif des interruptions pour la validation médicale

**Workflow implémenté :**
```
START → Supervisor → DiagnosticAgent → Supervisor → PhysicianReview → Supervisor → ReportAgent → END
```

---

## 2. Composants Principaux

### 2.1 Supervisor (backend/app/nodes/supervisor.py)

**Rôle :** Orchestrateur central du workflow

**Fonctionnalités :**
- Point d'entrée du graphe LangGraph
- Décision des transitions basées sur l'état `next`
- Routage conditionnel vers les agents appropriés

**Logique de routage :**
```python
- WAITING_PATIENT → diagnostic_agent (continue le questionnaire)
- WAITING_PHYSICIAN → physician_review (demande validation médicale)
- physician_treatment présent → report_agent (génère rapport final)
- FINISH → END (termine le workflow)
```

**Justification :** Le pattern Supervisor permet une séparation claire entre l'orchestration et la logique métier de chaque agent, facilitant la maintenance et l'évolution du système.

---

### 2.2 DiagnosticAgent (backend/app/nodes/diagnostic_agent.py)

**Rôle :** Recueil des symptômes et génération de synthèse clinique

**Fonctionnalités :**
- Questionnaire dynamique de 5 questions
- Génération de synthèse clinique via LLM
- Intégration MCP pour informations sur les médicaments
- Détection des red flags potentiels

**Justification :** L'approche itérative avec questions permet un recueil progressif des informations, imitant le processus médical réel. L'intégration MCP démontre l'interopérabilité avec des services externes.

---

### 2.3 PhysicianReview (backend/app/nodes/physician_review.py)

**Rôle :** Validation médicale avec Human-in-the-Loop

**Fonctionnalités :**
- Interruption LangGraph pour saisie humaine
- Présentation de la synthèse clinique au médecin
- Validation et complément du plan de traitement

**Justification :** L'utilisation de `interrupt()` de LangGraph permet une intégration native du HITL dans le workflow, observable dans LangGraph Studio. C'est un pattern recommandé pour les workflows nécessitant une validation humaine.

**Code clé :**
```python
from langgraph.types import interrupt

physician_input = interrupt({
    "type": "physician_review",
    "message": review_prompt,
    "required_fields": ["treatment"]
})
```

---

### 2.4 ReportAgent (backend/app/nodes/report_agent.py)

**Rôle :** Génération du rapport final et PDF

**Fonctionnalités :**
- Synthèse de toutes les informations
- Génération de rapport structuré
- Création PDF automatique

**Justification :** Centralisation de la génération de rapport assure la cohérence des formats et facilite l'évolution des templates.

---

## 3. Gestion des Sessions et Threads

### 3.1 Thread Management (backend/app/api.py)

**Choix :** Utilisation de UUID pour les thread_id avec MemorySaver de LangGraph

**Justification :**
- **Unicité :** UUID garantit l'unicité des sessions
- **Persistance :** MemorySaver permet la reprise des workflows interrompus
- **Scalabilité :** Supporte plusieurs consultations simultanées
- **Observabilité :** Chaque thread est traçable dans LangSmith

**Endpoints implémentés :**
```python
POST /sessions/start          # Création d'une nouvelle session
POST /consultation/start      # Démarrage consultation avec thread_id
POST /consultation/resume     # Reprise avec réponse patient
POST /consultation/physician  # Validation médecin
GET  /consultation/{thread_id}         # État consultation
GET  /consultation/{thread_id}/report  # Rapport final
```

**Justification des endpoints :** Ces endpoints respectent les exigences du cahier des charges et permettent une intégration fluide avec le frontend Streamlit.

---

## 4. État du Système (State Management)

### 4.1 MedicalState (backend/app/state.py)

**Structure :**
```python
class MedicalState(TypedDict):
    messages: list
    next: Literal["diagnostic_agent", "physician_review", "report_agent", "WAITING_PATIENT", "FINISH"]
    patient_case: str
    question_count: int
    patient_answers: list
    current_question: str
    diagnostic_summary: str
    interim_care: str
    physician_treatment: str
    final_report: str
    pdf_file: str
    physician_review_required: bool
```

**Justification :**
- Le champ `next` pilote le workflow via le Supervisor
- TypedDict assure la validation des types
- Structure extensible pour ajouter de nouveaux champs

---

## 5. Intégration MCP (Model Context Protocol)

### 5.1 MCP Client (backend/app/tools/mcp_client.py)

**Rôle :** Interrogation du serveur MCP pour informations sur les médicaments

**Justification :** MCP est un standard émergent pour l'interopérabilité des IA. Son utilisation démontre la capacité du système à s'intégrer avec des services externes de manière standardisée.

**Serveur MCP :** `mcp_server/server.py` - Simulation d'une base de données de médicaments

---

## 6. API FastAPI

### 6.1 Design des Endpoints

**Choix :** RESTful API avec Pydantic pour la validation

**Justification :**
- FastAPI offre une performance élevée et une documentation automatique
- Pydantic assure la validation des entrées/sorties
- Compatible avec les standards web modernes

**Gestion des erreurs :**
```python
if thread_id not in sessions:
    raise HTTPException(status_code=404, detail="Session not found")
```

---

## 7. Frontend Streamlit

### 7.1 Interface Utilisateur (frontend/app.py)

**Choix :** Streamlit pour le frontend

**Justification :**
- Développement rapide en Python
- Intégration native avec l'API FastAPI
- Adapté pour les prototypes et démonstrations
- Supporte les widgets interactifs

---

## 8. Observabilité et Monitoring

### 8.1 LangSmith Tracing

**Configuration :**
```env
LANGSMITH_API_KEY=lsv2_pt_...
LANGSMITH_TRACING_V2=true
LANGSMITH_PROJECT=medical-diagnostic-system
```

**Justification :** LangSmith permet de tracer toutes les exécutions, les appels LLM, les durées et les tokens utilisés, essentiel pour le debugging et l'optimisation.

### 8.2 LangGraph Studio

**Utilisation :** Visualisation du workflow en temps réel

**Justification :** Permet de démontrer les transitions entre nœuds, les interruptions et les états intermédiaires, comme exigé par le cahier des charges.

---

## 9. Tests et Scénarios

### 9.1 Scénarios de Test (backend/tests/test_scenarios.py)

**3 scénarios obligatoires implémentés :**

1. **Syndrome respiratoire simple**
   - Symptômes légers, pas de red flags
   - Validation: traitement conservateur

2. **Cas avec red flags**
   - Symptômes inquiétants (douleur thoracique, fièvre élevée)
   - Validation: traitement urgent

3. **Cas bénin**
   - Symptômes mineurs
   - Validation: auto-soins suffisant

**Justification :** Ces tests couvrent les cas d'usage principaux et démontrent la capacité du système à gérer différentes situations cliniques.

---

## 10. Sécurité et Bonnes Pratiques

### 10.1 Gestion des Secrets

**Approche :** Variables d'environnement via `.env`

**Justification :** Séparation des secrets du code source, best practice de sécurité.

### 10.2 Validation des Entrées

**Approche :** Pydantic BaseModel pour tous les endpoints

**Justification :** Validation automatique des types et des formats, prévention des injections.

---

## 11. Performance et Scalabilité

### 11.1 Checkpointing

**Choix :** MemorySaver de LangGraph

**Justification :** Permet la reprise des workflows interrompus sans persistance complexe. Pour la production, PostgreSQL ou Redis pourrait être utilisé.

### 11.2 Gestion Concurrente

**Approche :** Dictionnaire `sessions` en mémoire

**Justification :** Suffisant pour le prototype. Pour la production, une base de données avec Redis serait recommandée.

---

## 12. Évolution Future

### 12.1 Améliorations Possibles

1. **Persistance des consultations :** Stockage en base de données pour l'historique
2. **Authentification :** Sécurisation des endpoints avec JWT
3. **Notifications :** Alertes pour les médecins lors des red flags
4. **MLM avancé :** Intégration de modèles spécialisés pour chaque étape
5. **Multi-langue :** Support de plusieurs langues

---

## 13. Conformité au Cahier des Charges

### 13.1 Points Couverts

✅ **Supervisor orchestrateur réel**
- Point d'entrée du workflow
- Logique conditionnelle de routage
- Retour du contrôle après chaque agent

✅ **Workflow LangGraph complet**
- PhysicianReview intégré dans le graphe
- Interruptions LangGraph natives
- Transition: physician_review → supervisor → report_agent

✅ **Endpoints FastAPI obligatoires**
- POST /sessions/start
- POST /consultation/start
- POST /consultation/resume
- POST /consultation/physician
- GET /consultation/{thread_id}
- GET /consultation/{thread_id}/report

✅ **Gestion thread_id/sessions**
- Génération UUID
- Stockage par thread_id
- Récupération consultation

✅ **Interruptions observables**
- Utilisation de interrupt()
- Reprise avec Command(resume=...)
- Visible dans LangGraph Studio

✅ **État "next" exploité**
- Champ "next" dans MedicalState
- Utilisé par Supervisor pour piloter le workflow

✅ **Démonstration des transitions**
- Logs dans LangSmith
- Visualisation LangGraph Studio
- Checkpoints propres

✅ **Tests des 3 scénarios**
- Syndrome respiratoire simple
- Cas avec red flags
- Cas bénin

✅ **Documentation technique**
- Ce document d'architecture
- Justifications détaillées

⚠️ **Historique consultation (bonus)**
- Non implémenté (optionnel)

---

## 14. Conclusion

L'architecture adoptée répond aux exigences du cahier des charges en utilisant les patterns modernes de multi-agents avec LangGraph. Le Supervisor assure une orchestration claire, les interruptions LangGraph permettent un Human-in-the-Loop natif, et l'API RESTful facilite l'intégration avec des frontends variés.

Les choix techniques (LangGraph, FastAPI, Streamlit, MCP) sont justifiés par leur maturité, leur performance et leur adéquation aux besoins pédagogiques du projet.
