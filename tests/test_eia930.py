from datetime import date

from ercot_cold.eia930 import extract

HEADER = (
    '"Balancing Authority","Data Date","Hour Number","Local Time at End of Hour",'
    '"UTC Time at End of Hour","Demand Forecast (MW)","Demand (MW)","Net Generation (MW)",'
    '"Total Interchange (MW)","Net Generation (MW) from Natural Gas",'
    '"Net Generation (MW) from Wind","Net Generation (MW) from Natural Gas (Adjusted)"'
)


def row(ba: str, utc: str, demand: str) -> str:
    values = f'"70,000","{demand}","50,000","-100","30,000","2,000","1"'
    return f'"{ba}","02/15/2021","1","x","{utc}",' + values


def test_extract_keeps_one_ba_and_the_dates_and_strips_commas() -> None:
    text = "\n".join(
        [
            HEADER,
            row("ERCO", "02/15/2021 07:00:00 AM", "48,500"),
            row("MISO", "02/15/2021 07:00:00 AM", "90,000"),
            row("ERCO", "02/25/2021 07:00:00 AM", "40,000"),
        ]
    )
    (r,) = extract(text, date(2021, 2, 14), date(2021, 2, 21))
    assert r["time"] == "2021-02-15T07:00:00+00:00"
    assert r["load_mw"] == "48500" and r["demand_forecast_mw"] == "70000"
    assert r["gen_natural_gas_mw"] == "30000" and r["gen_wind_mw"] == "2000"
    assert "gen_natural_gas_(adjusted)_mw" not in r
