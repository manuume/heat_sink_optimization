import numpy as np
from run_simulation import run_simulation

# --- Optimal parameters found by the genetic algorithm ---
optimal_params = {
    'base_width': 0.1,
    'base_height': 0.01,
    'fin_height': 0.07301,
    'fin_thickness': 0.009899,
    'num_fins': 9,
}

print("Running verification simulation on the optimized parameters...")

# --- Run the full physics simulation ---
actual_temp = run_simulation(optimal_params)

print("\n--- Verification Complete ---")
print(f"AI Predicted Temperature: 19.34 K")
print(f"Actual Simulated Temperature: {actual_temp:.2f} K")

# --- Analyze the result ---
difference = abs(actual_temp - 19.34)
print(f"Difference: {difference:.2f} K")

if difference < 2.0: # Using our model's MAE as a rough guide
    print("\nResult: Success! The simulation result closely matches the AI's prediction.")
else:
    print("\nResult: The simulation result differs significantly from the prediction.")
