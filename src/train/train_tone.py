import pandas as pd

from datasets import Dataset
from sklearn.model_selection import train_test_split

from src.models.base_trainer import BaseTrainer


MODEL_NAME = "roberta-base"


print("Loading dataset...")

df = pd.read_csv("data/raw/data/final_dataset.csv")

df = df[df["tone"] != "unknown"]

df = df[["text", "tone"]]

# Use more data for better tone classification
df = df.sample(min(30000, len(df)), random_state=42)

label_map = {
    "professional": 0,
    "frustrated": 1,
    "aggressive": 2
}

df["label"] = df["tone"].map(label_map)

print(f"Dataset Size: {len(df)}")

train_df, test_df = train_test_split(
    df,
    test_size=0.2,
    random_state=42,
    stratify=df["label"]
)

print(f"Train Size: {len(train_df)}")
print(f"Test Size: {len(test_df)}")

train_dataset = Dataset.from_pandas(
    train_df[["text", "label"]]
)

test_dataset = Dataset.from_pandas(
    test_df[["text", "label"]]
)

trainer_obj = BaseTrainer(
    model_name=MODEL_NAME,
    num_labels=3
)

print("Tokenizing training data...")

train_dataset = train_dataset.map(
    trainer_obj.tokenize_function,
    batched=True
)

print("Tokenizing test data...")

test_dataset = test_dataset.map(
    trainer_obj.tokenize_function,
    batched=True
)

train_dataset.set_format(
    type="torch",
    columns=[
        "input_ids",
        "attention_mask",
        "label"
    ]
)

test_dataset.set_format(
    type="torch",
    columns=[
        "input_ids",
        "attention_mask",
        "label"
    ]
)

trainer_obj.train(
    train_dataset=train_dataset,
    test_dataset=test_dataset,
    output_dir="models/saved/tone",
    num_epochs=5,
    learning_rate=1.5e-5
)