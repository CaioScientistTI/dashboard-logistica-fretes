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
from decimal import Decimal
from pathlib import Path
from typing import Any

DEFAULT_CSV = Path(__file__).resolve().parent / "entregas_ficticias_transportadora.csv"

REQUIRED_COLUMNS = frozenset(
    {
        "id_entrega",
        "data_coleta",
        "data_prevista",
        "data_entrega",
        "cliente",
        "rota",
        "tipo_carga",
        "veiculo",
        "peso_kg",
        "distancia_km",
        "custo_frete_rs",
        "valor_cobrado_rs",
        "status_prazo",
        "dias_atraso",
    }
)


def load_deliveries(csv_path: Path = DEFAULT_CSV) -> list[dict[str, str]]:
    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        header = set(reader.fieldnames or [])
        missing = sorted(REQUIRED_COLUMNS - header)
        if missing:
            raise ValueError(
                f"Colunas obrigatórias ausentes no CSV: {', '.join(missing)}"
            )
        return list(reader)


def _money(value: str) -> Decimal:
    return Decimal(value.strip())


def compute_kpis(rows: list[dict[str, str]]) -> dict[str, Any]:
    if not rows:
        raise ValueError("O arquivo CSV não possui registros de entrega.")

    missing_keys = sorted(REQUIRED_COLUMNS - set(rows[0].keys()))
    if missing_keys:
        raise ValueError(
            f"Registros inválidos — colunas ausentes: {', '.join(missing_keys)}"
        )

    total_deliveries = len(rows)
    on_time = 0
    total_revenue = Decimal("0")
    total_cost = Decimal("0")
    total_km = Decimal("0")
    total_weight_kg = Decimal("0")
    delay_days_late: list[int] = []

    by_route: dict[str, dict[str, Any]] = defaultdict(
        lambda: {
            "deliveries": 0,
            "on_time": 0,
            "km": Decimal("0"),
            "cost": Decimal("0"),
            "revenue": Decimal("0"),
        }
    )
    by_client: dict[str, dict[str, Any]] = defaultdict(
        lambda: {
            "deliveries": 0,
            "on_time": 0,
            "cost": Decimal("0"),
            "revenue": Decimal("0"),
        }
    )
    by_vehicle: dict[str, dict[str, Any]] = defaultdict(
        lambda: {
            "deliveries": 0,
            "on_time": 0,
            "km": Decimal("0"),
            "cost": Decimal("0"),
            "revenue": Decimal("0"),
        }
    )
    by_cargo: dict[str, dict[str, Any]] = defaultdict(
        lambda: {
            "deliveries": 0,
            "on_time": 0,
            "cost": Decimal("0"),
            "revenue": Decimal("0"),
        }
    )

    for row in rows:
        is_on_time = 1 if row["status_prazo"].strip().lower() == "no prazo" else 0
        on_time += is_on_time

        cost = _money(row["custo_frete_rs"])
        rev = _money(row["valor_cobrado_rs"])
        km = _money(row["distancia_km"])
        weight = _money(row["peso_kg"])
        delay_days = int(row["dias_atraso"])

        if delay_days < 0:
            raise ValueError(
                f"Entrega {row['id_entrega']} possui dias_atraso negativo ({delay_days})."
            )
        if delay_days > 0:
            delay_days_late.append(delay_days)

        total_cost += cost
        total_revenue += rev
        total_km += km
        total_weight_kg += weight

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

        vehicle = by_vehicle[row["veiculo"]]
        vehicle["deliveries"] += 1
        vehicle["on_time"] += is_on_time
        vehicle["km"] += km
        vehicle["cost"] += cost
        vehicle["revenue"] += rev

        cargo = by_cargo[row["tipo_carga"]]
        cargo["deliveries"] += 1
        cargo["on_time"] += is_on_time
        cargo["cost"] += cost
        cargo["revenue"] += rev

    delayed = total_deliveries - on_time
    total_margin = total_revenue - total_cost
    dates = sorted(r["data_coleta"] for r in rows)

    route_summary = sorted(
        (
            {
                "rota": name,
                "entregas": int(stats["deliveries"]),
                "otif_pct": round((stats["on_time"] / stats["deliveries"]) * 100, 1),
                "custo_por_km": round(float(stats["cost"] / stats["km"]), 2)
                if stats["km"]
                else 0.0,
                "margem_pct": round(
                    float(((stats["revenue"] - stats["cost"]) / stats["revenue"]) * 100),
                    1,
                )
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
                "faturamento_rs": round(float(stats["revenue"]), 2),
                "margem_rs": round(float(stats["revenue"] - stats["cost"]), 2),
                "otif_pct": round((stats["on_time"] / stats["deliveries"]) * 100, 1),
            }
            for name, stats in by_client.items()
        ),
        key=lambda item: item["faturamento_rs"],
        reverse=True,
    )

    vehicle_summary = sorted(
        (
            {
                "veiculo": name,
                "entregas": int(stats["deliveries"]),
                "otif_pct": round((stats["on_time"] / stats["deliveries"]) * 100, 1),
                "custo_por_km": round(float(stats["cost"] / stats["km"]), 2)
                if stats["km"]
                else 0.0,
                "margem_pct": round(
                    float(((stats["revenue"] - stats["cost"]) / stats["revenue"]) * 100),
                    1,
                )
                if stats["revenue"]
                else 0.0,
            }
            for name, stats in by_vehicle.items()
        ),
        key=lambda item: item["entregas"],
        reverse=True,
    )

    cargo_summary = sorted(
        (
            {
                "tipo_carga": name,
                "entregas": int(stats["deliveries"]),
                "otif_pct": round((stats["on_time"] / stats["deliveries"]) * 100, 1),
                "margem_rs": round(float(stats["revenue"] - stats["cost"]), 2),
            }
            for name, stats in by_cargo.items()
        ),
        key=lambda item: item["entregas"],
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
        "faturamento_total_rs": round(float(total_revenue), 2),
        "custo_total_rs": round(float(total_cost), 2),
        "margem_bruta_rs": round(float(total_margin), 2),
        "margem_bruta_pct": round(float((total_margin / total_revenue) * 100), 1)
        if total_revenue
        else 0.0,
        "distancia_total_km": round(float(total_km)),
        "custo_medio_por_km_rs": round(float(total_cost / total_km), 2)
        if total_km
        else 0.0,
        "peso_total_toneladas": round(float(total_weight_kg / Decimal("1000")), 1),
        "rotas": route_summary,
        "clientes": client_summary,
        "por_veiculo": vehicle_summary,
        "por_tipo_carga": cargo_summary,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Calcula KPIs do dataset fictício de fretes."
    )
    parser.add_argument(
        "--csv", type=Path, default=DEFAULT_CSV, help="Caminho para o CSV de entregas."
    )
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
