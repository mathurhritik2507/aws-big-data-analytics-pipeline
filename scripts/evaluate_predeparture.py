"""Evaluate flight delay using only scheduled, pre-departure features."""
import argparse
import json
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.dummy import DummyClassifier
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUM = ["Month", "DayofMonth", "DayOfWeek", "CRSDepTime", "CRSArrTime", "CRSElapsedTime", "Distance"]
CAT = ["UniqueCarrier", "Origin", "Dest"]

def evaluate(df):
    df = df.loc[df["Delayed"].isin(["Y", "N"])].copy()
    df["Year"] = pd.to_numeric(df["Year"], errors="raise")
    years = sorted(df["Year"].unique())
    if len(years) < 2:
        raise ValueError("At least two years required for temporal holdout")
    features = [c for c in NUM + CAT if c in df]
    if not features:
        raise ValueError("No approved scheduled features found")
    for c in set(NUM) & set(features):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    train, test = df[df.Year < years[-1]], df[df.Year == years[-1]]
    y_train, y_test = train.Delayed.map({"N": 0, "Y": 1}), test.Delayed.map({"N": 0, "Y": 1})
    if y_train.nunique() != 2 or y_test.nunique() != 2:
        raise ValueError("Both splits must contain both labels")
    def preprocess():
        return ColumnTransformer([
            ("numeric", Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())]), [c for c in NUM if c in features]),
            ("category", Pipeline([("impute", SimpleImputer(strategy="most_frequent")), ("encode", OneHotEncoder(handle_unknown="ignore"))]), [c for c in CAT if c in features])
        ])
    results = {"features": features, "holdout_year": int(years[-1]), "train_rows": len(train), "test_rows": len(test)}
    for name, estimator in [("baseline", DummyClassifier(strategy="prior")), ("logistic", LogisticRegression(max_iter=1000))]:
        model = Pipeline([("preprocess", preprocess()), ("model", estimator)])
        model.fit(train[features], y_train)
        pred = model.predict(test[features])
        results[name] = {"classification": classification_report(y_test, pred, output_dict=True, zero_division=0), "confusion_matrix": confusion_matrix(y_test, pred, labels=[0,1]).tolist(), "roc_auc": roc_auc_score(y_test, model.predict_proba(test[features])[:,1])}
    return results

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="+")
    args = parser.parse_args()
    print(json.dumps(evaluate(pd.concat([pd.read_csv(p) for p in args.csv], ignore_index=True)), indent=2))
