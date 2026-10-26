"""thermal_record.py — keep the model rack's temperature curve with a run (P07a, H1).
Plain English: the thermal model remembers its temperature every half second; this writes that curve and the moments the BMC went away and came back into the run's
folder as thermal.json, so the console can draw it from the real run. A MODEL of ours, not real hardware (label inside the file)."""
from __future__ import annotations
import json
from pathlib import Path

LABEL = "thermal model of ours (fixed numbers, docs/phases/P07a-closure-and-bmc-update/PLAN.md section 4): not real hardware; fan behaviour during a real BMC reset is unverified"


def write_thermal(run_dir: Path, svc, marks: dict) -> None:
    """svc: the ThermalService; marks: {name: model time in seconds}, e.g. bmc_restart_s, bmc_back_s, prepared_s. Never raises (evidence must not break a run)."""
    try:
        pl = svc.plant
        with pl.lock:
            hist = [[t, round(temp, 2), round(duty, 1)] for (t, temp, duty) in pl.history]
        st = svc.state()
        doc = {"model": True, "label": LABEL, "limit_c": pl.LIMIT_C, "start_c": pl.START_C, "samples": hist, "marks": marks,
               "alarms": st["host"]["alarms"], "host_tripped": st["host"]["tripped"], "max_temp_c": st["plant"]["max_temp_c"], "board_on_bmc_loss": st["plant"]["on_bmc_loss"]}
        (Path(run_dir) / "thermal.json").write_text(json.dumps(doc))
    except Exception:
        pass
