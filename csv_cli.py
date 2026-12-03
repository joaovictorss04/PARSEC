"""Executa o motor com arquivo CSV e escreve o resultado na saída padrão."""
import argparse
import csv
from dataclasses import asdict, fields
from datetime import date
import sys

from balance import Balance, Observation, simulate


def read_rows(handle):
    reader = csv.DictReader(handle)
    expected = {"unidade", "data", "chuva_mm", "etp_mm", "cad_mm"}
    if not expected.issubset(reader.fieldnames or []):
        raise ValueError("Cabeçalho esperado: unidade,data,chuva_mm,etp_mm,cad_mm")
    rows = []
    for line, row in enumerate(reader, 2):
        try:
            rows.append(Observation(
                row["unidade"].strip(),
                date.fromisoformat(row["data"].strip()),
                float(row["chuva_mm"]),
                float(row["etp_mm"]),
                float(row["cad_mm"]),
            ))
        except (ValueError, TypeError, AttributeError) as exc:
            raise ValueError(f"Linha {line}: revise data e valores numéricos") from exc
    if not rows:
        raise ValueError("O CSV não contém observações.")
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_csv", help="CSV UTF-8; decimais com ponto")
    args = parser.parse_args(argv)
    try:
        with open(args.input_csv, encoding="utf-8-sig", newline="") as handle:
            result = simulate(read_rows(handle))
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(2, f"Erro: {exc}\n")
    writer = csv.DictWriter(sys.stdout, fieldnames=[field.name for field in fields(Balance)],
                            lineterminator="\n")
    writer.writeheader()
    writer.writerows(map(asdict, result))


if __name__ == "__main__":
    main()
