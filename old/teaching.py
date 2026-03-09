import json
import os

TEACHING_FILE = "data/teaching.json"


def load_teaching():

    if not os.path.exists(TEACHING_FILE):
        return {}

    with open(TEACHING_FILE, "r") as f:
        return json.load(f)


def save_teaching(data):

    with open(TEACHING_FILE, "w") as f:
        json.dump(data, f)


def register_step(step, feature):

    data = load_teaching()

    step = str(step)

    if step not in data:
        data[step] = []

    data[step].append(feature)

    save_teaching(data)

    print(f"Step {step} recorded")


def get_teaching_data():

    return load_teaching()
