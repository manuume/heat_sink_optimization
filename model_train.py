import pandas as pd
import lightgbm as lgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error
import joblib
import matplotlib.pyplot as plt

# --- Configuration ---
DATA_FILE = "heatsink_data.csv"
MODEL_FILE = "model.joblib"

# --- Load Data ---
df = pd.read_csv(DATA_FILE)

features = ['fin_height', 'fin_thickness', 'num_fins']
target = 'max_temperature'

X = df[features]
y = df[target]

# --- Split Data ---
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# --- Train Model ---
model = lgb.LGBMRegressor(
    objective='regression_l1',
    n_estimators=1000,
    learning_rate=0.05,
    num_leaves=31,
    max_depth=-1,
    subsample=0.8,
    colsample_bytree=0.8,
    random_state=42
)

model.fit(
    X_train, y_train,
    eval_set=[(X_test, y_test)],
    eval_metric='mae',
    callbacks=[lgb.early_stopping(100, verbose=False)]
)

# --- Evaluate Model ---
predictions = model.predict(X_test)
mae = mean_absolute_error(y_test, predictions)
print(f"Model Mean Absolute Error (MAE): {mae:.4f} K")

# --- Save Model ---
joblib.dump(model, MODEL_FILE)
print(f"Model saved to {MODEL_FILE}")

# --- Visualize Results ---
plt.figure(figsize=(10, 8))
plt.scatter(y_test, predictions, alpha=0.6, edgecolors='k')
plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], '--r', linewidth=2)
plt.xlabel("Actual Maximum Temperature (K)")
plt.ylabel("Predicted Maximum Temperature (K)")
plt.title("Model Performance: Actual vs. Predicted")
plt.grid(True)
plt.show()
