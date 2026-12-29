"""Analisador reproduzível de KPIs logísticos sobre o dataset fictício de fretes.

Uso:
    python3 analyze_freights.py
    python3 analyze_freights.py --json
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

DEFAULT_CSV = Path(__file__).resolve().parent / "entregas_ficticias_transportadora.csv"


def load_deliveries(csv_path: Path = DEFAULT_CSV) -> list[dict[str, str]]:
    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def compute_kpis(rows: list[dict[str, str]]) -> dict[str, Any]:
    if not rows:
        raise ValueError("O arquivo CSV não possui registros de entrega.")

    total_deliveries = len(rows)
    on_time = sum(1 for r in rows if r["status_prazo"].strip().lower() == "no prazo")
    delayed = total_deliveries - on_time

    total_revenue = sum(float(r["valor_cobrado_rs"]) for r in rows)
    total_cost = sum(float(r["custo_frete_rs"]) for r in rows)
    total_margin = total_revenue - total_cost
    total_km = sum(float(r["distancia_km"]) for r in rows)
    total_weight_kg = sum(float(r["peso_kg"]) for r in rows)
    delay_days_late = [int(r["dias_atraso"]) for r in rows if int(r["dias_atraso"]) > 0]

    by_route: dict[str, dict[str, float]] = defaultdict(
        lambda: {"deliveries": 0, "on_time": 0, "km": 0.0, "cost": 0.0, "revenue": 0.0}
    )
    by_client: dict[str, dict[str, float]] = defaultdict(
        lambda: {"deliveries": 0, "on_time": 0, "cost": 0.0, "revenue": 0.0}
    )

    for row in rows:
        is_on_time = 1 if row["status_prazo"].strip().lower() == "no prazo" else 0
        cost = float(row["custo_frete_rs"])
        rev = float(row["valor_cobrado_rs"])
        km = float(row["distancia_km"])

        route = by_route[row["rota"]]
        route["deliveries"] += 1
        route["on_time"] += is_on_time
        route["km"] += km
        route["cost"] += cost
        route["revenue"] += rev

        client = by_client[row["cliente"]]
        client["deliveries"] += 1
        client["on_time"] += is_on_time
        client["cost"] += cost
        client["revenue"] += rev

    dates = sorted(r["data_coleta"] for r in rows)

    route_summary = sorted(
        (
            {
                "rota": name,
                "entregas": int(stats["deliveries"]),
                "otif_pct": round((stats["on_time"] / stats["deliveries"]) * 100, 1),
                "custo_por_km": round(stats["cost"] / stats["km"], 2) if stats["km"] else 0.0,
                "margem_pct": round(((stats["revenue"] - stats["cost"]) / stats["revenue"]) * 100, 1)
                if stats["revenue"]
                else 0.0,
            }
            for name, stats in by_route.items()
        ),
        key=lambda item: item["entregas"],
        reverse=True,
    )

    client_summary = sorted(
        (
            {
                "cliente": name,
                "entregas": int(stats["deliveries"]),
                "faturamento_rs": round(stats["revenue"], 2),
                "margem_rs": round(stats["revenue"] - stats["cost"], 2),
                "otif_pct": round((stats["on_time"] / stats["deliveries"]) * 100, 1),
            }
            for name, stats in by_client.items()
        ),
        key=lambda item: item["faturamento_rs"],
        reverse=True,
    )

    return {
        "periodo": {"inicio": dates[0], "fim": dates[-1]},
        "total_entregas": total_deliveries,
        "entregas_no_prazo": on_time,
        "entregas_atrasadas": delayed,
        "otif_pct": round((on_time / total_deliveries) * 100, 1),
        "atraso_medio_dias_quando_atrasa": round(
            sum(delay_days_late) / len(delay_days_late), 2
        )
        if delay_days_late
        else 0.0,
        "faturamento_total_rs": round(total_revenue, 2),
        "custo_total_rs": round(total_cost, 2),
        "margem_bruta_rs": round(total_margin, 2),
        "margem_bruta_pct": round((total_margin / total_revenue) * 100, 1)
        if total_revenue
        else 0.0,
        "distancia_total_km": int(total_km),
        "custo_medio_por_km_rs": round(total_cost / total_km, 2) if total_km else 0.0,
        "peso_total_toneladas": round(total_weight_kg / 1000.0, 1),
        "rotas": route_summary,
        "clientes": client_summary,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Calcula KPIs do dataset fictício de fretes.")
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV, help="Caminho para o CSV de entregas.")
    parser.add_argument("--json", action="store_true", help="Imprime saída em JSON.")
    args = parser.parse_args()

    summary = compute_kpis(load_deliveries(args.csv))
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return

    print(f"Período: {summary['periodo']['inicio']} a {summary['periodo']['fim']}")
    print(
        f"Entregas: {summary['total_entregas']} | No prazo: {summary['entregas_no_prazo']} "
        f"({summary['otif_pct']}%) | Atrasadas: {summary['entregas_atrasadas']}"
    )
    print(
        f"Faturamento: R$ {summary['faturamento_total_rs']:,.2f} | "
        f"Custo: R$ {summary['custo_total_rs']:,.2f} | "
        f"Margem: R$ {summary['margem_bruta_rs']:,.2f} ({summary['margem_bruta_pct']}%)"
    )
    print(
        f"Distância total: {summary['distancia_total_km']:,} km | "
        f"Custo/km: R$ {summary['custo_medio_por_km_rs']:.2f} | "
        f"Peso total: {summary['peso_total_toneladas']} t"
    )


if __name__ == "__main__":
    main()
