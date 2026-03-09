import csv
import os

FILE = "data/dataset.csv"

def init_dataset():

    if not os.path.exists(FILE):

        os.makedirs("data", exist_ok=True)

        with open(FILE,"w",newline="") as f:

            writer = csv.writer(f)

            header = ["label"]

            for i in range(42):
                header.append(f"f{i}")

            writer.writerow(header)


def save_sample(label, feature):

    with open(FILE,"a",newline="") as f:

        writer = csv.writer(f)

        writer.writerow([label] + list(feature))