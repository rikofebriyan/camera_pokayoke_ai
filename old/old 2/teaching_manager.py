# teaching_manager.py

import json
import os

FILE="data/teaching.json"

def load():

    if not os.path.exists(FILE):
        return {}

    with open(FILE) as f:
        return json.load(f)

def save(data):

    with open(FILE,"w") as f:
        json.dump(data,f)

def save_step(step,feature):

    data=load()

    step=str(step)

    if step not in data:
        data[step]=[]

    data[step].append(feature)

    save(data)

def get():

    return load()