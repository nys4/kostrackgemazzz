
import pandas as pd
import numpy as np

# =====================================================
# KOSTTRACK - PENGUJIAN PREDIKSI LINEAR REGRESSION
# Model A: Fitur Numerik
# Dataset: Student Expense Dataset Kaggle
# =====================================================

DATASET_FILE = "kosttrack_dataset_150.csv"

# 1. Membaca dataset
df = pd.read_csv(DATASET_FILE)

# 2. Menentukan target
expense_columns = [
    "housing",
    "food",
    "transportation",
    "books_supplies",
    "entertainment",
    "personal_care",
    "technology",
    "health_wellness",
    "miscellaneous"
]

y = df[expense_columns].sum(axis=1).to_numpy(dtype=float)

# 3. Menentukan fitur Model A
feature_columns = [
    "age",
    "monthly_income",
    "financial_aid",
    "tuition"
]

X = df[feature_columns].to_numpy(dtype=float)

# 4. Membagi data training dan testing
np.random.seed(42)

indices = np.random.permutation(len(X))

split_index = int(0.8 * len(X))

train_indices = indices[:split_index]
test_indices = indices[split_index:]

X_train = X[train_indices]
X_test = X[test_indices]

y_train = y[train_indices]
y_test = y[test_indices]

# 5. Normalisasi fitur
means = X_train.mean(axis=0)
stds = X_train.std(axis=0)

stds[stds == 0] = 1

X_train_scaled = (X_train - means) / stds
X_test_scaled = (X_test - means) / stds

# 6. Melatih Linear Regression
X_train_final = np.column_stack([
    np.ones(len(X_train_scaled)),
    X_train_scaled
])

coefficients = np.linalg.lstsq(
    X_train_final,
    y_train,
    rcond=None
)[0]

# 7. Prediksi data testing
X_test_final = np.column_stack([
    np.ones(len(X_test_scaled)),
    X_test_scaled
])

y_pred = X_test_final @ coefficients

# 8. Menghitung evaluasi
mae = np.mean(np.abs(y_test - y_pred))

rmse = np.sqrt(
    np.mean((y_test - y_pred) ** 2)
)

ss_res = np.sum((y_test - y_pred) ** 2)
ss_tot = np.sum((y_test - np.mean(y_test)) ** 2)

r2 = 1 - ss_res / ss_tot if ss_tot != 0 else 0

# 9. Menampilkan perbandingan prediksi
print("\n========== HASIL PREDIKSI ==========")

for i in range(len(y_test)):
    print(
        f"Data {i + 1}: "
        f"Aktual = {y_test[i]:.2f}, "
        f"Prediksi = {y_pred[i]:.2f}, "
        f"Selisih = {abs(y_test[i] - y_pred[i]):.2f}"
    )

# 10. Menampilkan evaluasi akhir
print("\n========== EVALUASI MODEL A ==========")

print("MAE:", round(float(mae), 2))
print("RMSE:", round(float(rmse), 2))
print("R2 Score:", round(float(r2), 4))

# 11. Menyimpan model
model = {
    "algorithm": "Linear Regression",
    "model_name": "Model A - Numeric Features",
    "features": feature_columns,
    "means": means.tolist(),
    "stds": stds.tolist(),
    "coefficients": coefficients.tolist(),
    "metrics": {
        "mae": float(mae),
        "rmse": float(rmse),
        "r2": float(r2)
    }
}

import json

with open(
    "linear_regression_model.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(model, file, indent=4)

print("\nModel berhasil disimpan!")
print("File: linear_regression_model.json")
