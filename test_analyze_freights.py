import unittest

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
        self.assertGreater(kpis["otif_pct"], 0)
        self.assertLessEqual(kpis["otif_pct"], 100)
        self.assertGreater(kpis["custo_medio_por_km_rs"], 0)

    def test_empty_dataset_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            compute_kpis([])


if __name__ == "__main__":
    unittest.main()
