import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from analyze_freights import compute_kpis, load_deliveries


class FreightKpiTests(unittest.TestCase):
    def test_dataset_integrity_and_kpi_bounds(self) -> None:
        rows = load_deliveries()
        self.assertEqual(len(rows), 420)

        kpis = compute_kpis(rows)
        self.assertEqual(
            kpis["entregas_no_prazo"] + kpis["entregas_atrasadas"],
            kpis["total_entregas"],
        )
        self.assertAlmostEqual(
            kpis["faturamento_total_rs"] - kpis["custo_total_rs"],
            kpis["margem_bruta_rs"],
            places=2,
        )
        self.assertEqual(len(kpis["rotas"]), 6)
        self.assertEqual(len(kpis["clientes"]), 6)
        self.assertEqual(sum(r["entregas"] for r in kpis["rotas"]), 420)
        self.assertEqual(sum(c["entregas"] for c in kpis["clientes"]), 420)
        self.assertEqual(sum(v["entregas"] for v in kpis["por_veiculo"]), 420)
        self.assertEqual(sum(t["entregas"] for t in kpis["por_tipo_carga"]), 420)
        self.assertGreater(kpis["otif_pct"], 0)
        self.assertLessEqual(kpis["otif_pct"], 100)
        self.assertGreater(kpis["custo_medio_por_km_rs"], 0)

    def test_empty_dataset_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            compute_kpis([])

    def test_missing_columns_raises_value_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad_csv = Path(tmp) / "bad.csv"
            bad_csv.write_text("id_entrega,cliente\n1,Alfa\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Colunas obrigatórias ausentes"):
                load_deliveries(bad_csv)

    def test_negative_delay_days_raises_value_error(self) -> None:
        rows = load_deliveries()
        broken = [dict(rows[0], dias_atraso="-3")]
        with self.assertRaisesRegex(ValueError, "negativo"):
            compute_kpis(broken)

    def test_cli_json_output_is_valid_and_complete(self) -> None:
        script = Path(__file__).resolve().parent / "analyze_freights.py"
        proc = subprocess.run(
            [sys.executable, str(script), "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["total_entregas"], 420)
        self.assertIn("por_veiculo", payload)
        self.assertIn("por_tipo_carga", payload)


if __name__ == "__main__":
    unittest.main()
