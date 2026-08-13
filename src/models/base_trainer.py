from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    Trainer,
    TrainingArguments
)

from sklearn.metrics import (
    accuracy_score,
    precision_recall_fscore_support
)

import numpy as np
import torch


class BaseTrainer:

    def __init__(self, model_name, num_labels):

        self.tokenizer = AutoTokenizer.from_pretrained(
            model_name
        )

        self.model = AutoModelForSequenceClassification.from_pretrained(
            model_name,
            num_labels=num_labels
        )

    def tokenize_function(self, examples):

        return self.tokenizer(
            examples["text"],
            truncation=True,
            padding="max_length",
            max_length=128
        )

    @staticmethod
    def compute_metrics(eval_pred):

        logits, labels = eval_pred

        predictions = np.argmax(
            logits,
            axis=-1
        )

        precision, recall, f1, _ = precision_recall_fscore_support(
            labels,
            predictions,
            average="weighted",
            zero_division=0
        )

        accuracy = accuracy_score(
            labels,
            predictions
        )

        return {
            "accuracy": accuracy,
            "precision": precision,
            "recall": recall,
            "f1": f1
        }

    def train(
        self,
        train_dataset,
        test_dataset,
        output_dir,
        num_epochs=3,
        learning_rate=2e-5
    ):

        training_args = TrainingArguments(
            output_dir=output_dir,

            learning_rate=learning_rate,

            per_device_train_batch_size=16,
            per_device_eval_batch_size=16,

            num_train_epochs=num_epochs,

            weight_decay=0.01,

            logging_steps=100,

            save_steps=500,

            eval_strategy="epoch",
            save_strategy="epoch",
            load_best_model_at_end=True,
            metric_for_best_model="f1",
            save_total_limit=1,
            fp16=torch.cuda.is_available(),

            report_to="none"
        )

        trainer = Trainer(
            model=self.model,
            args=training_args,

            train_dataset=train_dataset,
            eval_dataset=test_dataset,

            compute_metrics=self.compute_metrics
        )

        print("\n" + "=" * 60)
        print("Starting Training...")
        print("=" * 60 + "\n")

        trainer.train()

        print("\n" + "=" * 60)
        print("Evaluating Model...")
        print("=" * 60 + "\n")

        metrics = trainer.evaluate()

        print("\nEvaluation Results:")
        for key, value in metrics.items():
            print(f"{key}: {value}")

        print("\n" + "=" * 60)
        print("Saving Model...")
        print("=" * 60 + "\n")

        trainer.save_model(output_dir)

        print(f"Model saved to: {output_dir}")

        return trainer