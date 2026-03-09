import json
import os

FILE = "data/gestures.json"

def load():

    if not os.path.exists(FILE):
        return {}

    with open(FILE,"r") as f:
        return json.load(f)

def save(data):

    os.makedirs("data",exist_ok=True)

    with open(FILE,"w") as f:
        json.dump(data,f,indent=4)

def add(name):

    data = load()

    gid = str(len(data)+1)

    data[gid] = name

    save(data)

    return gid

def remove(gid):

    data = load()

    gid = str(gid)

    if gid in data:
        del data[gid]

    save(data)