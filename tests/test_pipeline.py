import json
import unittest
from pathlib import Path

from interpreter import execute_registry_entry


ROOT = Path(__file__).resolve().parents[1]


class PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads((ROOT / "ontology_schema.json").read_text())
        cls.data = json.loads(
            (ROOT / "data" / "synthetic_telemetry.json").read_text()
        )

    def test_dataset_and_registry_contract(self):
        self.assertEqual(len(self.data["telemetry"]), 100)
        self.assertEqual(
            set(self.schema["tools"]),
            {
                "get_site_summary",
                "get_regional_accounting_mismatch",
                "get_regional_consumption_calculated",
                "get_regional_accounting_summary",
                "get_site_historical_analytics",
                "get_global_summary_report",
                "count_sites",
                "get_sites_list",
                "get_top_sites",
            },
        )

    def test_documented_business_results(self):
        summary = execute_registry_entry(
            self.schema, self.data, "get_global_summary_report", {}
        )
        self.assertEqual(summary["count_missing_capacity"], 15)
        self.assertEqual(summary["count_missing_reading"], 15)
        self.assertEqual(summary["count_ghost_sites"], 3)
        self.assertEqual(summary["count_regional_mismatch"], 0)

        self.assertEqual(
            execute_registry_entry(
                self.schema,
                self.data,
                "count_sites",
                {"filters": {"solver_priority": "critical"}},
            ),
            65,
        )
        self.assertEqual(
            execute_registry_entry(
                self.schema,
                self.data,
                "count_sites",
                {"filters": {"solver_priority": "planned"}},
            ),
            4,
        )

        ghosts = execute_registry_entry(
            self.schema,
            self.data,
            "get_sites_list",
            {"filters": {"data_flags": "ghost_site"}},
        )
        self.assertEqual(
            [site["site_id"] for site in ghosts],
            ["SITE-0059", "SITE-0085", "SITE-0094"],
        )

        mismatch = execute_registry_entry(
            self.schema,
            self.data,
            "get_regional_accounting_mismatch",
            {"field": "month", "value": "2025-11"},
        )
        self.assertEqual(mismatch, [])

        accounting = execute_registry_entry(
            self.schema,
            self.data,
            "get_regional_accounting_summary",
            {"match_field": "month", "match_value": "2025-11"},
        )
        self.assertEqual(
            accounting["South Basin"]["fuel_consumption_qty_l"], 335.8
        )

        top_capacity = execute_registry_entry(
            self.schema,
            self.data,
            "get_top_sites",
            {
                "filters": {},
                "sort_by": "total_capacity_liters",
                "sort_order": "desc",
                "top_n": 5,
            },
        )
        self.assertEqual(
            [site["site_id"] for site in top_capacity],
            ["SITE-0009", "SITE-0014", "SITE-0015", "SITE-0019", "SITE-0024"],
        )

        top_cph = execute_registry_entry(
            self.schema,
            self.data,
            "get_top_sites",
            {
                "filters": {},
                "sort_by": "historical_cph",
                "sort_order": "desc",
                "top_n": 1,
            },
        )
        self.assertEqual(top_cph[0]["site_id"], "SITE-0011")
        self.assertEqual(top_cph[0]["historical_cph"], 5.90)

    def test_diagnostic_flags_match_measurements(self):
        for site in self.data["telemetry"]:
            with self.subTest(site=site["site_id"]):
                flags = site["data_flags"]
                capacity = site["total_capacity_liters"]
                fuel = site["fuel_level_after_refuel"]
                self.assertEqual("missing_reading" in flags, fuel is None)
                self.assertEqual("missing_capacity" in flags, capacity == 0)
                self.assertEqual(
                    "fuel_exceeds_capacity" in flags,
                    capacity > 0 and fuel is not None and fuel > capacity,
                )
                self.assertEqual(
                    "cph_exceeds_rated" in flags,
                    site["historical_cph"] > site["rated_cph_max"],
                )
                if not capacity or fuel is None:
                    self.assertIsNone(site["service_parameters"]["fill_volume_l"])

    def test_data_firewall_exports_large_result(self):
        result = execute_registry_entry(
            self.schema, self.data, "get_sites_list", {"filters": {}}
        )
        self.assertEqual(result["status"], "exported_to_file")
        self.assertEqual(result["total_records"], 100)
        export_path = Path(result["file_path"])
        self.assertTrue(export_path.exists())
        self.addCleanup(export_path.unlink, missing_ok=True)


if __name__ == "__main__":
    unittest.main()
