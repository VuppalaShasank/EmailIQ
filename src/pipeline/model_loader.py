# src/pipeline/model_loader.py

import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification


class ModelLoader:

    def __init__(self):

        self.device = torch.device(
            "cuda" if torch.cuda.is_available() else "cpu"
        )

        self.models = {}
        self.tokenizers = {}

        model_paths = {
            "politeness": "models/saved/politeness",
            "tone": "models/saved/tone",
            "sarcasm": "models/saved/sarcasm",
            "passive_aggressive": "models/saved/passive_aggressive",
            "intent": "models/saved/intent",
            "urgency": "models/saved/urgency",
            "power_dynamic": "models/saved/power_dynamic"
        }

        for name, path in model_paths.items():

            print(f"Loading {name}...")

            self.tokenizers[name] = AutoTokenizer.from_pretrained(
                path
            )

            self.models[name] = AutoModelForSequenceClassification.from_pretrained(
                path
            ).to(self.device)

            self.models[name].eval()

        print("\nAll models loaded successfully.")