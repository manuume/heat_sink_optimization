import joblib
import numpy as np
from geneticalgorithm import geneticalgorithm as ga

# --- Load the Trained Model ---
MODEL_FILE = "model.joblib"
model = joblib.load(MODEL_FILE)

# --- Define the Objective Function ---
# This is what the optimizer will try to minimize.
def objective_function(X):
    # The optimizer passes a 1D array, so we reshape it for the model
    # X[0] = fin_height, X[1] = fin_thickness, X[2] = num_fins
    design_params = np.array(X).reshape(1, -1)
    
    # Get the model's prediction
    predicted_temp = model.predict(design_params)
    
    return predicted_temp[0]

# --- Define the Search Space ---
# [min, max] for each variable
var_boundaries = np.array([
    [0.02, 0.08],      # fin_height
    [0.002, 0.01],     # fin_thickness
    [2, 10]            # num_fins
])

# Variable types: 'int' for integer, 'real' for continuous
var_types = np.array([
    'real',
    'real',
    'int'
])

# --- Run the Optimizer ---
ga_model = ga(
    function=objective_function,
    dimension=3,
    variable_type_mixed=var_types,
    variable_boundaries=var_boundaries
)

ga_model.run()

# --- Print the Results ---
best_solution = ga_model.best_variable
best_performance = ga_model.best_function

print(f"Lowest Predicted Temperature: {best_performance:.2f} K")
print("Optimal Design Parameters:")
print(f"  - Fin Height:     {best_solution[0]:.4f} m")
print(f"  - Fin Thickness:  {best_solution[1]:.4f} m")
print(f"  - Number of Fins: {int(best_solution[2])}")
