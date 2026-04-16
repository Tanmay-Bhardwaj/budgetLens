import os
import json
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification, Trainer, TrainingArguments
from datasets import Dataset

MODEL_NAME = "ProsusAI/finbert"

def load_data():
    with open("training_data.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    
    label_map = {"negative": 0, "neutral": 1, "positive": 2}
    
    texts = [item['text'] for item in data]
    labels = [label_map[item['label'].lower()] for item in data]
    
    return Dataset.from_dict({"text": texts, "label": labels})

def compute_metrics(eval_pred):
    import numpy as np
    logits, labels = eval_pred
    predictions = np.argmax(logits, axis=-1)
    return {"accuracy": (predictions == labels).mean()}

def train():
    print("Loading Dataset...")
    dataset = load_data()
    dataset = dataset.train_test_split(test_size=0.1)
    
    print("Loading Tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    
    def tokenize_function(examples):
        return tokenizer(examples["text"], padding="max_length", truncation=True, max_length=128)

    tokenized_datasets = dataset.map(tokenize_function, batched=True)
    
    print("Loading Model...")
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME, num_labels=3)
    
    training_args = TrainingArguments(
        output_dir="./finbert_tuned",
        evaluation_strategy="epoch",
        learning_rate=2e-5,
        per_device_train_batch_size=16,
        per_device_eval_batch_size=16,
        num_train_epochs=3,
        weight_decay=0.01,
        logging_dir='./logs',
        save_strategy="epoch",
    )
    
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized_datasets["train"],
        eval_dataset=tokenized_datasets["test"],
        compute_metrics=compute_metrics,
    )
    
    print("Starting Training...")
    trainer.train()
    
    print("Saving Model...")
    trainer.save_model("./budgetlens_finbert")
    tokenizer.save_pretrained("./budgetlens_finbert")
    print("Done!")

if __name__ == "__main__":
    train()
