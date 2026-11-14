import pandas as pd
import fatpack
import rainflow
import numpy as np
import os
import sys

if len(sys.argv) != 2:
    print("Aufruf: python fatpackrainflow.py <Zeitreihen-CSV mit Spalte 'Battery SOC'>")
    sys.exit(1)
CSV_FILE_PATH = sys.argv[1]
SOC_COLUMN_NAME = 'Battery SOC'

CYCLES_AT_100_DOD = 12616
CYCLES_AT_80_DOD = 14795

EOL_CAPACITY_PERCENT = 80.0
K_VALUES_TO_TEST = [4, 8, 16, 32, 64, 96]

PARAM_A = float(CYCLES_AT_100_DOD)

PARAM_B = -np.log(CYCLES_AT_80_DOD / PARAM_A) / np.log(0.80)

print("Berechnete Degradations-Parameter:")
print(f"PARAM_A = {PARAM_A:.0f}")
print(f"PARAM_B = {PARAM_B:.4f}\n")

def calculate_base_damage(rainflow_cycles):
    total_damage = 0.0
    for depth, count in rainflow_cycles:
        if depth > 0:
            cycles_to_failure_Nf = PARAM_A * (depth ** -PARAM_B)
            cycle_damage = count / cycles_to_failure_Nf
            total_damage += cycle_damage
    return total_damage

def calculate_remaining_capacity(damage):
    total_capacity_loss = 100.0 - EOL_CAPACITY_PERCENT
    current_loss = min(damage, 1.0) * total_capacity_loss
    remaining_capacity = 100.0 - current_loss
    return remaining_capacity

try:
    df = pd.read_csv(CSV_FILE_PATH, index_col=0)
    df.index = pd.to_datetime(df.index, errors='coerce', utc=True)
    df[SOC_COLUMN_NAME] = pd.to_numeric(df[SOC_COLUMN_NAME], errors='coerce')
    df.dropna(subset=[SOC_COLUMN_NAME], inplace=True)
    df = df[df.index.notna()]
except Exception as e:
    print(f"FEHLER beim Laden der Daten: {e}")
    exit()

unique_months = df.resample('MS').first().index
num_months = len(unique_months)
results_df = pd.DataFrame(index=pd.RangeIndex(1, num_months + 1, name='monat'))
results_df['datum'] = [d.strftime('%Y-%m') for d in unique_months]
final_damages = {}

for k in K_VALUES_TO_TEST:
    print(f"\nVerarbeite für k = {k} (Zeitfenster: {k*15/60:.2f} Stunden)")
    monthly_damages = []
    monthly_capacities = []
    for i, end_date in enumerate(unique_months):
        print(f"\r   Analysiere Monat {i+1}/{num_months}...", end="")
        df_cumulative = df.loc[df.index <= end_date]
        if len(df_cumulative) < (2 * k + 1):
            monthly_damages.append(0.0)
            monthly_capacities.append(100.0)
            continue
        soc_series = df_cumulative[SOC_COLUMN_NAME].to_numpy()
        reversals, _ = fatpack.find_reversals(soc_series, k=k)
        if len(reversals) < 2:
            cycles = []
        else:
            cycles = rainflow.count_cycles(reversals)
        damage = calculate_base_damage(cycles)
        capacity = calculate_remaining_capacity(damage)
        monthly_damages.append(damage)
        monthly_capacities.append(capacity)
    results_df[f'schaedigung_k_{k}'] = monthly_damages
    results_df[f'restkapazitaet_k_{k}'] = monthly_capacities
    final_damages[k] = monthly_damages[-1]
    print(f"\n Finaler Schaden für k={k}: {final_damages[k]:.4f}")

input_directory = os.path.dirname(CSV_FILE_PATH)
input_filename = os.path.basename(CSV_FILE_PATH)
output_filename = f"rainflow_{input_filename}"
output_path = os.path.join(input_directory, output_filename)
results_df.to_csv(output_path, index=False, float_format='%.6f', sep=';')

print(f"Ergebnisse in Datei gespeichert:\n{output_path}")
print(results_df.head())

print("\nStabilitätsanalyse der k-Werte")
previous_k = None
previous_damage = None
for k, damage in final_damages.items():
    if previous_k is not None:
        if previous_damage > 0:
            percentage_change = ((damage - previous_damage) / previous_damage) * 100
        else:
            percentage_change = float('inf')
        print(f"Abweichung von k={previous_k} zu k={k}: {percentage_change:+.2f} %")
    previous_k = k
    previous_damage = damage