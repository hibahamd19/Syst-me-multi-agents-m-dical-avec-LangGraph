"""
Test complet du workflow médical avec étape médecin
"""
from backend.app.graph import graph
from backend.app.nodes.report_agent import report_agent


# Étape 1: Workflow complet jusqu'à WAITING_PHYSICIAN
print("\n" + "="*60)
print("🔄 ÉTAPE 1: DIAGNOSTIC ET QUESTIONS")
print("="*60)

state = {
    "patient_case": "Toux et fatigue",
    "question_count": 0,
    "patient_answers": []
}

result = graph.invoke(state)

print(f"\n✅ État après diagnostic: {result['next']}")
print(f"📊 Synthèse: {result['diagnostic_summary'][:200]}...")
print(f"💊 Soins intermédiaires: {result['interim_care']}")


# Étape 2: Validation médecin et rapport final
print("\n" + "="*60)
print("👨‍⚕️ ÉTAPE 2: VALIDATION MÉDECIN")
print("="*60)

result["physician_treatment"] = """
Diagnostic: Syndrome viral bénin
Traitement recommandé:
- Paracétamol 500mg x3/jour pendant 3 jours
- Repos obligatoire 48h
- Hydratation régulière
- Consultation si aggravation ou persistance >7 jours
"""
result["next"] = "report_agent"

final_result = report_agent(result)

print(f"\n✅ Rapport généré: {final_result['next']}")
print(f"📄 Fichier PDF: {final_result.get('pdf_file', 'Non généré')}")


# Étape 3: Affichage du rapport final
print("\n" + "="*60)
print("📋 RAPPORT FINAL")
print("="*60)

print(final_result["final_report"])

print("\n" + "="*60)
print("✨ WORKFLOW COMPLET RÉUSSI!")
print("="*60 + "\n")
