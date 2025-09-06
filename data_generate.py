import numpy as np
import pandas as pd
from tqdm import tqdm
from run_simulation import run_simulation

# --- Configuration ---
NUM_SAMPLES = 1000
OUTPUT_FILE = "heatsink_data.csv"

# --- Define the Parameter Space ---
# We will generate random values within these ranges
PARAM_RANGES = {
    'base_width': [0.1, 0.1],
    'base_height': [0.01, 0.01],
    'fin_height': [0.02, 0.08],
    'fin_thickness': [0.002, 0.01],
    'num_fins': [2, 10]
}

# --- Data Generation Loop ---
results = []
for i in tqdm(range(NUM_SAMPLES)):
    
    params = {
        'base_width': PARAM_RANGES['base_width'][0],
        'base_height': PARAM_RANGES['base_height'][0],
        'fin_height': np.random.uniform(*PARAM_RANGES['fin_height']),
        'fin_thickness': np.random.uniform(*PARAM_RANGES['fin_thickness']),
        'num_fins': np.random.randint(*PARAM_RANGES['num_fins'])
    }

    max_temp = run_simulation(params)
    
    if max_temp != np.inf:
        result_row = params.copy()
        result_row['max_temperature'] = max_temp
        results.append(result_row)

# --- Save to CSV ---
df = pd.DataFrame(results)
df.to_csv(OUTPUT_FILE, index=False)

print(f"\nData generation complete. Saved {len(df)} valid samples to {OUTPUT_FILE}")
