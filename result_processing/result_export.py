from pathlib import Path
import pandas as pd
import pickle
from utils import convert_datetime_to_string 
from config import RESULTS_DIR
from params.scenario_config import (
    INITIAL_BATTERY_CAPACITY, SYSTEM_POWER,
    START_DATE, END_DATE, PSEUDO_END_DATE
)
from .filename_creator import create_random_filename
from config_column_names import ColumnNamesClean as CC



from pathlib import Path
import pandas as pd
import pickle
from utils import convert_datetime_to_string
from config import RESULTS_DIR
from params.scenario_config import (
    INITIAL_BATTERY_CAPACITY, SYSTEM_POWER,
    START_DATE, END_DATE, PSEUDO_END_DATE
)
from .filename_creator import create_random_filename

def _date_to_str(d):
    # robust für date/datetime/str
    if isinstance(d, (pd.Timestamp, )):
        return d.strftime("%Y-%m-%d")
    try:
        return pd.to_datetime(d).strftime("%Y-%m-%d")
    except Exception:
        return str(d).replace(" ", "_").replace(":", "-")



def export_results(df_timeseries: pd.DataFrame,
                   df_attrs: pd.DataFrame,
                   df_params: pd.DataFrame):
    results_dir = RESULTS_DIR
    random_id = Path(create_random_filename())
    outdir = results_dir / random_id
    outdir.mkdir(parents=True, exist_ok=True)

    c_rate = round(SYSTEM_POWER / INITIAL_BATTERY_CAPACITY, 2)
    start_date = PSEUDO_END_DATE if PSEUDO_END_DATE is not None else START_DATE  # nur für Reihenfolge?
    # Falls du START/END logisch als Range willst, nimm die beiden separat:
    start_s = _date_to_str(START_DATE)
    end_s   = _date_to_str(PSEUDO_END_DATE if PSEUDO_END_DATE is not None else END_DATE)
    date_range = f"{start_s}_to_{end_s}"

    filename = f"CRate_{c_rate}_{date_range}_{random_id}"

    excel_path  = outdir / f"{filename}.xlsx"
    pickle_path = outdir / f"{filename}.pkl"
    csv_basestem = outdir / filename

    # Nur einmal aggregieren und weiterreichen
    df_attrs_month, df_attrs_year = aggregate_weekly_dataframe_to_month_and_year(df_attrs)

    # Optional: Param-Check (wirft sauberen Fehler statt Silent-Fail)
    if not {"Parameter", "Value"}.issubset(df_params.columns):
        raise ValueError("df_params benötigt Spalten 'Parameter' und 'Value'.")

    params_dict_for_pickle = df_params.set_index('Parameter')['Value'].to_dict()

    export_to_pickle(df_timeseries, df_attrs, df_attrs_month, df_attrs_year, params_dict_for_pickle, pickle_path)
    export_to_excel(df_timeseries, df_attrs, df_attrs_month, df_attrs_year, df_params, excel_path)
    export_to_csv(df_timeseries, df_attrs, df_attrs_month, df_attrs_year, df_params, csv_basestem)

def export_to_pickle(df_timeseries: pd.DataFrame,
                     df_attrs: pd.DataFrame,
                     df_attrs_month: pd.DataFrame,
                     df_attrs_year: pd.DataFrame,
                     param_data: dict,
                     path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        'timeseries': df_timeseries,
        'attributes': df_attrs,
        'attributes_month': df_attrs_month,
        'attributes_year': df_attrs_year,
        'config': param_data
    }
    with open(path, 'wb') as f:
        pickle.dump(payload, f)

def export_to_excel(df_timeseries: pd.DataFrame,
                    df_attrs: pd.DataFrame,
                    df_attrs_month: pd.DataFrame,
                    df_attrs_year: pd.DataFrame,
                    df_params: pd.DataFrame,
                    path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)

    def fmt(df):
        return convert_datetime_to_string(df)

    with pd.ExcelWriter(path, engine='xlsxwriter') as writer:
        fmt(df_timeseries).to_excel(writer, sheet_name='Data')
        fmt(df_attrs).to_excel(writer, sheet_name='Attributes', index=True)
        fmt(df_attrs_month).to_excel(writer, sheet_name='Attributes_Monthly', index=True)
        fmt(df_attrs_year).to_excel(writer, sheet_name='Attributes_Yearly', index=True)
        df_params.to_excel(writer, sheet_name='Params', index=False)

def export_to_csv(df_timeseries: pd.DataFrame,
                  df_attrs: pd.DataFrame,
                  df_attrs_month: pd.DataFrame,
                  df_attrs_year: pd.DataFrame,
                  df_params: pd.DataFrame,
                  basestem: Path):
    outdir = basestem.parent
    outdir.mkdir(parents=True, exist_ok=True)

    base = basestem.name
    ts_path         = outdir / f"Timeseries_{base}.csv"
    attr_path       = outdir / f"Attributes_{base}.csv"
    attr_month_path = outdir / f"Attributes_Monthly_{base}.csv"
    attr_year_path  = outdir / f"Attributes_Yearly_{base}.csv"
    par_path        = outdir / f"Params_{base}.csv"

    df_ts_fmt = convert_datetime_to_string(df_timeseries)
    df_ts_fmt.to_csv(ts_path, index=True)
    df_attrs.to_csv(attr_path, index=True)
    df_attrs_month.to_csv(attr_month_path, index=True)
    df_attrs_year.to_csv(attr_year_path, index=True)
    df_params.to_csv(par_path, index=False)


def aggregate_weekly_dataframe_to_month_and_year(df_attrs: pd.DataFrame):
    df = df_attrs.copy()
    df.index = pd.to_datetime(df.index, errors="raise")
    if getattr(df.index, "tz", None) is not None:
        df.index = df.index.tz_localize(None)
    df = df.sort_index()

    # Nur diese Spalten als "last" statt "sum"
    last_cols = [c for c in [
        CC.REST_CAPACITY_CYCLE,
        CC.BATTERY_CAPACITY,
        CC.EFFICIENCY_SYS,
    ] if c in df.columns]

    def _agg(freq, name):
        g = df.groupby(df.index.to_period(freq))
        out = g.sum(numeric_only=True)
        if last_cols:
            out[last_cols] = g[last_cols].last()
        out.index.name = name
        return out

    df_monthly = _agg("M", "Month")
    df_yearly  = _agg("Y", "Year")
    return df_monthly, df_yearly



