import torch
import torch.nn.functional as F

from src.pipeline.model_loader import ModelLoader
from rules.passive_aggressive_rules import accumulate_pa_score


class EmailAnalyzer:
    def __init__(self):
        loader = ModelLoader()
        self.models = loader.models
        self.tokenizers = loader.tokenizers
        self.device = loader.device

        self.label_maps = {
            "politeness": {
                0: "impolite",
                1: "polite"
            },
            "tone": {
                0: "professional",
                1: "frustrated",
                2: "aggressive"
            },
            "sarcasm": {
                0: "neutral",
                1: "sarcastic"
            },
            "passive_aggressive": {
                0: "neutral",
                1: "passive_aggressive"
            },
            "intent": {
                0: "request",
                1: "follow-up",
                2: "complaint"
            },
            "urgency": {
                0: "low",
                1: "medium",
                2: "high"
            },
            "power_dynamic": {
                0: "peer",
                1: "upward",
                2: "downward"
            }
        }

    def predict(self, text):
        results = {}

        for task in self.models:
            tokenizer = self.tokenizers[task]
            model = self.models[task]

            inputs = tokenizer(
                text,
                return_tensors="pt",
                truncation=True,
                padding=True,
                max_length=128
            )

            inputs = {k: v.to(self.device) for k, v in inputs.items()}

            with torch.no_grad():
                outputs = model(**inputs)
                probs = F.softmax(outputs.logits, dim=-1)[0]

                pred_idx = int(torch.argmax(probs).item())
                pred_label = self.label_maps[task][pred_idx]
                confidence = float(probs[pred_idx].item() * 100)

                all_scores = {
                    self.label_maps[task][i]: float(probs[i].item() * 100)
                    for i in range(len(probs))
                }

            results[task] = {
                "label": pred_label,
                "confidence": round(confidence, 2),
                "scores": all_scores
            }

        # ---------------------------------------------------------------
        # Hybrid Override: Rule engines can override model predictions
        # ---------------------------------------------------------------
        from rules.sarcasm_rules import detect_sarcasm
        from rules.urgency_rules import classify_urgency
        from rules.power_dynamic_rules import classify_power

        overrides = {
            "passive_aggressive": accumulate_pa_score(text),
            "sarcasm": detect_sarcasm(text),
            "urgency": classify_urgency(text),
            "power_dynamic": classify_power(text)
        }

        for task, (rule_label, rule_conf) in overrides.items():
            default_classes = {"passive_aggressive": "neutral", "sarcasm": "neutral", "urgency": "low", "power_dynamic": "peer"}
            
            # If the rule engine detected a non-default label, it's a Tier 1 match -> OVERRIDE.
            if rule_label != default_classes[task]:
                # Force a high confidence so it displays clearly as an override
                final_conf = max(rule_conf * 100, 95.0)
                results[task] = {
                    "label": rule_label,
                    "confidence": final_conf,
                    "scores": {
                        rule_label: final_conf,
                        default_classes[task]: 100.0 - final_conf,
                    },
                    "source": "rule_override",
                }
            else:
                results[task]["source"] = "model"

        return results