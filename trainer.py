import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import joblib
import os

DATASET = "data/dataset.csv"
MODEL = "model/pose_model.pkl"


def train_model():

    df = pd.read_csv(DATASET)

    X = df.drop(columns=["label"]).values
    y = df["label"].values

    model = RandomForestClassifier(n_estimators=200)

    model.fit(X,y)

    os.makedirs("model",exist_ok=True)

    joblib.dump(model,MODEL)

    print("Training selesai")