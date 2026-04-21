from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from lin_and_tian_exp import generate_lin_and_tian_instance
from my_solver import MultiMarketApproxSolver, MultiMarketProblem, MultiMarketSolution

# 與 lin_and_tian_exp_final.exper_lin_and_tian 相同之輸出根目錄（相對於「目前工作目錄」）
OUTPUT_DIR = Path("./outputs")
XLSX_PATH = OUTPUT_DIR / "lin_tian_solutions_full.xlsx"
JSONL_PATH = OUTPUT_DIR / "lin_tian_solutions_full.jsonl"
REPRO_INFO_PATH = OUTPUT_DIR / "lin_tian_solutions_repro_info.txt"


def _open_facility_indices(x: list[int]) -> str:
    return ",".join(str(j) for j, v in enumerate(x) if v == 1)


def _revenue_and_fixed_cost(p: MultiMarketProblem, x: list[int | float]) -> tuple[float, float]:
    revenue = 0.0
    for i in p.I_set:
        a_sum = sum(p.a[i][j] * x[j] for j in p.J_set)
        revenue += p.g[i].at(a_sum)
    f_sum = sum(p.f[j] * x[j] for j in p.J_set)
    return revenue, f_sum


def _write_repro_info(path: Path) -> None:
    lines = [
        f"python: {sys.version.split()[0]} ({sys.executable})",
        f"numpy: {np.__version__}",
        f"pandas: {pd.__version__}",
    ]
    try:
        import gurobipy as gp

        lines.append(f"gurobipy: {gp.__version__}")
    except Exception as e:
        lines.append(f"gurobipy: (import failed: {e})")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def export_full_solutions() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    _write_repro_info(REPRO_INFO_PATH)
    print("Repro environment (also saved to repro info file):")
    print(REPRO_INFO_PATH.read_text(encoding="utf-8").rstrip())
    print()

    n_facilities = 100
    base_cols = [
        "S",
        "fixed_f",
        "file",
        "lambda",
        "z_app",
        "z_aug",
        "t_app",
        "t_aug",
        "n_open_app",
        "n_open_aug",
        "revenue_app",
        "construction_cost_app",
        "profit_recompute_app",
        "delta_z_app",
        "revenue_aug",
        "construction_cost_aug",
        "profit_recompute_aug",
        "delta_z_aug",
        "open_facilities_app",
        "open_facilities_aug",
    ]
    x_app_cols = [f"x_app_{j}" for j in range(n_facilities)]
    x_aug_cols = [f"x_aug_{j}" for j in range(n_facilities)]

    rows: list[dict] = []
    json_rows: list[dict] = []

    for S in [500, 1000, 2000]:
        for fixed_f in [100, 125, 150, 175, 200]:
            for file_name in ["capa", "capb", "capc"]:
                for K in [1, 2, 4]:
                    smi = generate_lin_and_tian_instance(file_name, K, S, fixed_f)

                    mmas = MultiMarketApproxSolver()
                    MultiMarketApproxSolver.record_time = True

                    mma_sol, mma_time = mmas.solve(
                        smi,
                        augmented=False,
                        situation=f"multiMarket_LP_solution_{file_name}_lambda_{K}_S_{S}_f_{fixed_f}_augmented_False",
                    )
                    mmaa_sol, mmaa_time = mmas.solve(
                        smi,
                        augmented=True,
                        situation=f"multiMarket_LP_solution_{file_name}_lambda_{K}_S_{S}_f_{fixed_f}_augmented_True",
                    )

                    x_app = [int(v) for v in mma_sol.get_sol()]
                    x_aug = [int(v) for v in mmaa_sol.get_sol()]

                    rev_app, fix_app = _revenue_and_fixed_cost(smi, x_app)
                    rev_aug, fix_aug = _revenue_and_fixed_cost(smi, x_aug)
                    profit_rc_app = rev_app - fix_app
                    profit_rc_aug = rev_aug - fix_aug

                    sol_check_app = MultiMarketSolution(smi, x_app)
                    sol_check_aug = MultiMarketSolution(smi, x_aug)

                    row = {
                        "S": S,
                        "fixed_f": fixed_f,
                        "file": file_name,
                        "lambda": K,
                        "z_app": mma_sol.obj,
                        "z_aug": mmaa_sol.obj,
                        "t_app": mma_time,
                        "t_aug": mmaa_time,
                        "n_open_app": x_app.count(1),
                        "n_open_aug": x_aug.count(1),
                        "revenue_app": rev_app,
                        "construction_cost_app": fix_app,
                        "profit_recompute_app": profit_rc_app,
                        "delta_z_app": profit_rc_app - mma_sol.obj,
                        "revenue_aug": rev_aug,
                        "construction_cost_aug": fix_aug,
                        "profit_recompute_aug": profit_rc_aug,
                        "delta_z_aug": profit_rc_aug - mmaa_sol.obj,
                        "open_facilities_app": _open_facility_indices(x_app),
                        "open_facilities_aug": _open_facility_indices(x_aug),
                    }
                    for j in range(n_facilities):
                        row[f"x_app_{j}"] = x_app[j]
                        row[f"x_aug_{j}"] = x_aug[j]
                    rows.append(row)

                    json_rows.append(
                        {
                            "S": S,
                            "fixed_f": fixed_f,
                            "file": file_name,
                            "lambda": K,
                            "z_app": mma_sol.obj,
                            "z_aug": mmaa_sol.obj,
                            "t_app": mma_time,
                            "t_aug": mmaa_time,
                            "n_open_app": row["n_open_app"],
                            "n_open_aug": row["n_open_aug"],
                            "revenue_app": rev_app,
                            "construction_cost_app": fix_app,
                            "profit_recompute_app": profit_rc_app,
                            "revenue_aug": rev_aug,
                            "construction_cost_aug": fix_aug,
                            "profit_recompute_aug": profit_rc_aug,
                            "open_facilities_app": row["open_facilities_app"],
                            "open_facilities_aug": row["open_facilities_aug"],
                            "x_app": x_app,
                            "x_aug": x_aug,
                            "obj_multiMarketSolution_app": sol_check_app.obj,
                            "obj_multiMarketSolution_aug": sol_check_aug.obj,
                        }
                    )

    df = pd.DataFrame(rows)
    column_order = base_cols + x_app_cols + x_aug_cols
    df = df.reindex(columns=column_order)
    df.to_excel(XLSX_PATH, index=False)

    with open(JSONL_PATH, "w", encoding="utf-8") as jf:
        for obj in json_rows:
            jf.write(json.dumps(obj, ensure_ascii=False) + "\n")

    print(f"Wrote {XLSX_PATH.resolve()}")
    print(f"Wrote {JSONL_PATH.resolve()}")
    print(f"Wrote {REPRO_INFO_PATH.resolve()}")
    print(f"Rows: {len(rows)}")


if __name__ == "__main__":
    export_full_solutions()
