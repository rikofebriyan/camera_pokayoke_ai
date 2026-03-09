import json
import os

FILE = "data/procedure.json"

def load():

    if not os.path.exists(FILE):
        return []

    with open(FILE) as f:
        return json.load(f)

def save(sequence):

    with open(FILE,"w") as f:
        json.dump(sequence,f,indent=4)