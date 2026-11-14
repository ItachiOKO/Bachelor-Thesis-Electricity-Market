import numpy as np
import pandas as pd
from config import (
    PATH_SRL_WORK_DATA,
)
from params.scenario_config import (
    PROFIT_FACTOR_SRL_POS,
    PROFIT_FACTOR_SRL_NEG,
    INITIAL_BATTERY_CAPACITY
)

from config_column_names import (
    ColumnNamesRaw as CR,
    ColumnNamesClean as CC,
)

from cost_calculator import calculate_specific_aging_cost

# Annahme: CC, CR, etc. sind wie zuvor definiert

def load_srl_work_cbmp_data(specific_aging_cost):
    df = pd.read_pickle(PATH_SRL_WORK_DATA).copy()
    df = df.sort_index()
    df.fillna(0.0, inplace=True)

    pos_raw = df[CR.SRL_POS_WORK_CBMP].to_numpy(dtype=float)
    neg_raw = df[CR.SRL_NEG_WORK_CBMP].to_numpy(dtype=float)

    mask_neg = (-neg_raw > specific_aging_cost / (2*INITIAL_BATTERY_CAPACITY) * PROFIT_FACTOR_SRL_NEG) & (pos_raw == 0.0)
    mask_pos = ( pos_raw > specific_aging_cost / (2*INITIAL_BATTERY_CAPACITY) * PROFIT_FACTOR_SRL_POS) & (neg_raw == 0.0)

    df[CC.SRL_NEG_WORK_CBMP] = np.where(mask_neg, neg_raw, np.nan)
    df[CC.SRL_POS_WORK_CBMP] = np.where(mask_pos, pos_raw, np.nan)

    step_h = 4.0 / 3600.0
    df[CC.SRL_POS_WORK_DT] = np.where(np.isnan(df[CC.SRL_POS_WORK_CBMP]), 0.0, step_h).astype(np.float32)
    df[CC.SRL_NEG_WORK_DT] = np.where(np.isnan(df[CC.SRL_NEG_WORK_CBMP]), 0.0, step_h).astype(np.float32)

    prices_15m = df[[CC.SRL_POS_WORK_CBMP, CC.SRL_NEG_WORK_CBMP]].resample('15min').mean()  # skipna=True default
    dt_15m     = df[[CC.SRL_POS_WORK_DT,   CC.SRL_NEG_WORK_DT  ]].resample('15min').sum()

    out = pd.concat([prices_15m, dt_15m], axis=1).fillna(0.0)
    return out

if __name__ == "__main__":

    specific_aging_cost = calculate_specific_aging_cost()
    df = load_srl_work_cbmp_data(specific_aging_cost)
    print(df)

    df = df.loc['2023-01-01':'2023-01-02']
    df.index = df.index.strftime('%Y-%m-%d %H:%M:%S')
    df.to_excel('srl_work_price.xlsx', index=True)

