# src/pipeline/predict.py

from src.pipeline.email_analyzer import EmailAnalyzer


analyzer = EmailAnalyzer()

email = input("\nEnter Email:\n\n")

results = analyzer.predict(email)

print("\nPredictions:\n")

for key, value in results.items():
    print(f"{key}: {value}")