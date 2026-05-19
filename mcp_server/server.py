from fastapi import FastAPI


app = FastAPI()


@app.get("/drug-info")
def drug_info(name: str):

    drugs = {

        "paracetamol": {
            "usage": "Fièvre et douleur",
            "dosage": "500mg"
        },

        "ibuprofen": {
            "usage": "Inflammation et douleur",
            "dosage": "400mg"
        }
    }

    return drugs.get(
        name.lower(),
        {
            "error": "Médicament non trouvé"
        }
    )