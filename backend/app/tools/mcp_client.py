import requests


def get_drug_info(name):

    response = requests.get(
        f"http://127.0.0.1:9000/drug-info?name={name}"
    )

    return response.json()