# FinBERT Fine-Tuning Module

This module contains the training configuration and dataset for fine-tuning `ProsusAI/finBERT` to specifically interpret India's Union Budget language and nuances.

## Files
- `training_data.json`: 600 accurately labeled sentiment examples (200 Positive, 200 Negative, 200 Neutral) encompassing Indian budget vocabulary (e.g. ₹ lakh crore, Nifty, Sensex, SEBI, RBI, PLI, Make in India).
- `train_full.py`: PyTorch HuggingFace Transformers script using PEFT (Parameter-Efficient Fine-Tuning) via LoRA or standard tuning.

## Run Training
`python train_full.py`
