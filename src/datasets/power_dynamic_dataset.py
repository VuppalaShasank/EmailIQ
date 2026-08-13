import pandas as pd
from datasets import Dataset
from sklearn.model_selection import train_test_split

LABEL_MAP = {"peer": 0, "upward": 1, "downward": 2}
CSV_PATH  = "data/raw/data/final_dataset.csv"


def load(sample=10000, seed=42):
    df = pd.read_csv(CSV_PATH)[["text", "power_dynamic"]].dropna()
    df = df.sample(min(sample, len(df)), random_state=seed)
    df["label"] = df["power_dynamic"].map(LABEL_MAP)
    tr, te = train_test_split(
        df, test_size=0.2, random_state=seed, stratify=df["label"]
    )
    return (
        Dataset.from_pandas(tr[["text", "label"]]),
        Dataset.from_pandas(te[["text", "label"]])
    )
