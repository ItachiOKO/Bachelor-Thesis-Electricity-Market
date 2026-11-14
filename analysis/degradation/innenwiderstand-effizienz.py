import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick

U_EMF = 3.2
I = 280.0
R_DCIR_initial = 0.000243

eta_initial = (U_EMF - I * R_DCIR_initial) / (U_EMF + I * R_DCIR_initial)

print("--- Resultierende mathematische Funktion ---")
print("Die relative Effizienz η_rel wird als Funktion des dezimalen Widerstandsanstiegs (ΔR_dec) berechnet.")
print("\nAllgemeine Formel:")
print("  η_rel(ΔR_dec) = [ (U_EMF - I * R_init * (1 + ΔR_dec)) / (U_EMF + I * R_init * (1 + ΔR_dec)) ] / η_init")
print("\nMit den eingesetzten Werten aus diesem Skript:")
print(f"  η_rel(ΔR_dec) = [ ({U_EMF} - {I} * {R_DCIR_initial} * (1 + ΔR_dec)) / ({U_EMF} + {I} * {R_DCIR_initial} * (1 + ΔR_dec)) ] / {eta_initial:.8f}")
print("="*50 + "\n")

def calculate_relative_efficiency(resistance_increase_decimal):
    r_current = R_DCIR_initial * (1 + resistance_increase_decimal)
    eta_current = (U_EMF - I * r_current) / (U_EMF + I * r_current)
    relative_efficiency = eta_current / eta_initial
    return relative_efficiency

x_values_percent_curve = np.arange(0, 201, 1)
x_values_decimal_curve = x_values_percent_curve / 100
y_values_percent_curve = calculate_relative_efficiency(x_values_decimal_curve) * 100

x_values_table = np.arange(0, 201, 10)
y_values_table = calculate_relative_efficiency(x_values_table / 100) * 100