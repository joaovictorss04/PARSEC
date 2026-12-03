import csv
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CsvCliTests(unittest.TestCase):
    def test_exemplo_gera_csv_com_saldo_por_unidade(self):
        result = subprocess.run(
            [sys.executable, 'csv_cli.py', 'examples/observacoes.csv'],
            cwd=ROOT, capture_output=True, text=True, check=True,
        )
        rows = list(csv.DictReader(result.stdout.splitlines()))
        self.assertTrue(rows)
        for row in rows:
            self.assertTrue(row['unit'])
            self.assertGreaterEqual(float(row['arm']), 0)
