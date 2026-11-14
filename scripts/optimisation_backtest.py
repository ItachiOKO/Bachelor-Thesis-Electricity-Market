from typing import Any, Dict
import logging
logging.getLogger('pyomo').setLevel(logging.WARNING)

import time
import pandas as pd
from typing import Dict
import pyomo.environ as pyo
from model.model_builder import setup_model, solve_model
from result_processing.pyomo_extractor import add_model_timeseries_results_to_df, add_model_atrs_results_to_df
from result_processing.result_export import export_results
from scripts.dataloader_pipeline import create_dataframe
import params.scenario_config as scenario_config
from params.scenario_config import (
    START_DATE,
    END_DATE,
    INITIAL_BATTERY_CAPACITY,
    EFFICIENCY_SYS,
    SYSTEM_POWER
)
from utils import get_params_as_dataframe
from cost_calculator import calculate_specific_aging_cost
from config_degradation import incremental_cal_capacity_degradation


def main_optimisation(df_data_period, initial_battery_capacity_for_year, initial_cycles, initial_cycles_eq, initial_efficiency, initial_stored_energy):
    model = setup_model(df_data_period, initial_battery_capacity_for_year, initial_cycles, initial_cycles_eq, initial_efficiency, initial_stored_energy)
    solve_model(model)
    print(f" profit: {pyo.value(model.OBJ)}")
    return model

# wir starten im 1. Jahr mit dem Anfangs-Batterie-Kapazität aus config. 
# Dann wird am Ende der Optimierung die neue Batterie-Kapazität gespeichert und als Startwert für das nächste Jahr verwendet.
# Genauso mit Cyclen_sum
def build_models_by_period(df_data: pd.DataFrame) -> Dict[pd.Timestamp, Any]:
    current_start_battery_capacity = INITIAL_BATTERY_CAPACITY
    current_start_efficiency = EFFICIENCY_SYS
    current_start_cycles = 0
    current_start_cycles_eq = 0
    current_start_stored_energy = 0
    days_elapsed = 0
    models_by_period: Dict[pd.Timestamp, Any] = {}

    # explizit: Woche endet Sonntag (anpassen auf W-MON etc. wenn nötig)
    for period_timestamp, df_data_period in df_data.groupby(pd.Grouper(freq='W-SUN')):
        if df_data_period.empty:
            continue

        week_start = df_data_period.index.min().normalize()
        week_end   = df_data_period.index.max().normalize()
        period_days = df_data_period.index.normalize().nunique()

        print(f"Baue Modell für Woche {week_start.date()}–{week_end.date()}, vergangene Tage: {days_elapsed}")

        start_time = time.time()
        model = main_optimisation(
            df_data_period,
            current_start_battery_capacity,
            current_start_cycles,
            current_start_cycles_eq,
            current_start_efficiency,
            current_start_stored_energy
        )
        print(f"{week_start.date()}–{week_end.date()}: {time.time() - start_time:.2f} Sekunden")

        # Key = Wochenstart
        models_by_period[week_start] = model

        # Zustände fortschreiben
        rest_capacity_of_period = float(pyo.value(model.v_BATTERY_CAPACITY[model.T.last()]))
        cal_degradation = incremental_cal_capacity_degradation(days_elapsed, days_elapsed + period_days)
        final_capacity_of_period = rest_capacity_of_period - cal_degradation
        current_start_battery_capacity = final_capacity_of_period
        days_elapsed += period_days

        if final_capacity_of_period <= 0.8 * INITIAL_BATTERY_CAPACITY:
            print(f"EOL erreicht in Woche {week_start.date()}–{week_end.date()}: {final_capacity_of_period:.2f} kWh")
            break

        current_start_efficiency   = pyo.value(model.v_EFFICIENCY_SYS[model.T.last()])
        current_start_cycles       = pyo.value(model.v_CYCLES_CUMSUM[model.T.last()])
        current_start_cycles_eq    = pyo.value(model.v_CYCLES_EQ_CUMSUM[model.T.last()])
        current_start_stored_energy= pyo.value(model.v_STORED_ENERGY[model.T.last()])

    return models_by_period


if __name__ == "__main__":
    specific_aging_cost = calculate_specific_aging_cost()
    df = create_dataframe(START_DATE, END_DATE, specific_aging_cost, debug=False)
    start_time = time.time()
    models_by_year = build_models_by_period(df)
    time_delta = time.time() - start_time

    df_timeseries = add_model_timeseries_results_to_df(df, models_by_year)
    df_attrs = add_model_atrs_results_to_df(models_by_year)

    #print(df_timeseries)
    print(df_attrs)
    params_data = get_params_as_dataframe(scenario_config)
    params_data.loc[0, 'Berechnungszeit Sekunden'] = time_delta
    params_data.loc[0, 'Berechnungszeit Minuten'] = time_delta/60
    params_data.loc[0, 'Berechnungszeit Stunden'] = time_delta/60/60

    export_results(df_timeseries, df_attrs, params_data)



