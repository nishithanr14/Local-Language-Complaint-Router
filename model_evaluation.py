import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)

import seaborn as sns
import matplotlib.pyplot as plt


# ---------------- LOAD DATA ----------------

data = pd.read_csv(
    "data/complaints.csv"
)


X = data["complaint"]
y = data["department"]



# ---------------- LOAD MODEL ----------------

model = joblib.load(
    "model/classifier.pkl"
)

vectorizer = joblib.load(
    "model/vectorizer.pkl"
)



# ---------------- SPLIT DATA ----------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)



# ---------------- VECTORIZE TEST DATA ----------------

X_test_vector = vectorizer.transform(
    X_test
)



# ---------------- PREDICTION ----------------

y_pred = model.predict(
    X_test_vector
)



# ---------------- EVALUATION ----------------


accuracy = accuracy_score(
    y_test,
    y_pred
)


precision = precision_score(
    y_test,
    y_pred,
    average="weighted"
)


recall = recall_score(
    y_test,
    y_pred,
    average="weighted"
)


f1 = f1_score(
    y_test,
    y_pred,
    average="weighted"
)



print("==============================")
print(" MODEL PERFORMANCE")
print("==============================")

print(
    f"Accuracy  : {accuracy*100:.2f}%"
)

print(
    f"Precision : {precision*100:.2f}%"
)

print(
    f"Recall    : {recall*100:.2f}%"
)

print(
    f"F1 Score  : {f1*100:.2f}%"
)



print("\nClassification Report")
print(
    classification_report(
        y_test,
        y_pred
    )
)



# ---------------- CONFUSION MATRIX ----------------


cm = confusion_matrix(
    y_test,
    y_pred
)


plt.figure(
    figsize=(8,6)
)


sns.heatmap(
    cm,
    annot=True,
    fmt="d",
    xticklabels=model.classes_,
    yticklabels=model.classes_
)


plt.xlabel(
    "Predicted"
)

plt.ylabel(
    "Actual"
)

plt.title(
    "Complaint Department Confusion Matrix"
)


plt.show()