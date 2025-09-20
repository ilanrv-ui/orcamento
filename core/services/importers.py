from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import List, Tuple

import pandas as pd
from pandas import DataFrame

from core.models import Account, CostCenter

REQUIRED_FIELDS = {"date", "cost_center_code", "account_code", "amount"}
COLUMN_ALIASES = {
    "data": "date",
    "date": "date",
    "centro_custo": "cost_center_code",
    "centro_custo_codigo": "cost_center_code",
    "cc_codigo": "cost_center_code",
    "conta": "account_code",
    "conta_codigo": "account_code",
    "valor": "amount",
    "historico": "memo",
    "descricao": "memo",
    "documento": "document_no",
    "documento_numero": "document_no",
}


@dataclass
class ParsedExpenseRow:
    date: date
    cost_center_code: str
    account_code: str
    amount: Decimal
    memo: str
    document_no: str

    @property
    def row_hash(self) -> str:
        key = "|".join(
            [
                self.date.isoformat(),
                self.cost_center_code,
                self.account_code,
                format(self.amount, "f"),
                self.memo,
                self.document_no,
            ]
        )
        return hashlib.sha256(key.encode("utf-8")).hexdigest()


class ExpenseImportError(Exception):
    pass


def read_expense_file(uploaded_file) -> DataFrame:
    suffix = Path(uploaded_file.name).suffix.lower()
    uploaded_file.seek(0)
    try:
        if suffix == ".csv":
            df = pd.read_csv(uploaded_file, sep=None, engine="python")
        elif suffix == ".xlsx":
            df = pd.read_excel(uploaded_file, engine="openpyxl")
        else:
            raise ExpenseImportError("Extensao de arquivo nao suportada.")
    except Exception as exc:
        raise ExpenseImportError(f"Falha ao ler arquivo: {exc}") from exc
    if df.empty:
        raise ExpenseImportError("Arquivo sem dados.")
    df.columns = [str(col).strip().lower() for col in df.columns]
    return df


def normalize_dataframe(df: DataFrame) -> DataFrame:
    renamed = {}
    for column in df.columns:
        if column in COLUMN_ALIASES:
            renamed[column] = COLUMN_ALIASES[column]
    df = df.rename(columns=renamed)
    missing = REQUIRED_FIELDS - set(df.columns)
    if missing:
        raise ExpenseImportError(
            "Colunas obrigatorias ausentes: " + ", ".join(sorted(missing))
        )
    if "memo" in df.columns:
        df["memo"] = df["memo"].fillna("")
    else:
        df["memo"] = ""
    if "document_no" in df.columns:
        df["document_no"] = df["document_no"].fillna("")
    else:
        df["document_no"] = ""
    return df


def parse_dataframe(df: DataFrame) -> Tuple[List[ParsedExpenseRow], List[str]]:
    rows: List[ParsedExpenseRow] = []
    errors: List[str] = []
    for idx, record in df.iterrows():
        raw_date = pd.to_datetime(record["date"], errors="coerce", dayfirst=True)
        if pd.isna(raw_date):
            errors.append(f"Linha {idx + 2}: data invalida.")
            continue
        cc_code = str(record["cost_center_code"]).strip()
        account_code = str(record["account_code"]).strip()
        if not cc_code or not account_code:
            errors.append(f"Linha {idx + 2}: codigo de centro de custo ou conta vazio.")
            continue
        try:
            amount = normalize_decimal(record["amount"])
        except InvalidOperation:
            errors.append(f"Linha {idx + 2}: valor invalido.")
            continue
        memo = str(record.get("memo", "")).strip()
        document_no = str(record.get("document_no", "")).strip()
        rows.append(
            ParsedExpenseRow(
                date=raw_date.date(),
                cost_center_code=cc_code,
                account_code=account_code,
                amount=amount,
                memo=memo,
                document_no=document_no,
            )
        )
    return rows, errors


def normalize_decimal(value) -> Decimal:
    if isinstance(value, Decimal):
        return value
    if isinstance(value, (int, float)):
        return Decimal(str(value))
    string_value = str(value).strip()
    if not string_value:
        raise InvalidOperation("empty")
    string_value = string_value.replace(" ", "")
    if "," in string_value and "." in string_value:
        cleaned = string_value.replace(".", "").replace(",", ".")
    elif "," in string_value:
        cleaned = string_value.replace(",", ".")
    else:
        cleaned = string_value
    return Decimal(cleaned)


def validate_rows(rows: List[ParsedExpenseRow]) -> Tuple[List[dict], List[str]]:
    cost_center_map = {
        cc.code: cc
        for cc in CostCenter.objects.filter(code__in={row.cost_center_code for row in rows})
    }
    account_map = {
        account.code: account
        for account in Account.objects.filter(code__in={row.account_code for row in rows})
    }
    valid_payload: List[dict] = []
    errors: List[str] = []
    for row in rows:
        cc = cost_center_map.get(row.cost_center_code)
        if not cc:
            errors.append(
                f"Centro de custo nao encontrado: {row.cost_center_code}"
            )
            continue
        if not cc.active:
            errors.append(
                f"Centro de custo inativo: {row.cost_center_code}"
            )
            continue
        account = account_map.get(row.account_code)
        if not account:
            errors.append(f"Conta contabil nao encontrada: {row.account_code}")
            continue
        if not account.active:
            errors.append(f"Conta contabil inativa: {row.account_code}")
            continue
        valid_payload.append(
            {
                "date": row.date.isoformat(),
                "cost_center_id": cc.id,
                "cost_center_code": row.cost_center_code,
                "account_id": account.id,
                "account_code": row.account_code,
                "amount": format(row.amount, "f"),
                "memo": row.memo,
                "document_no": row.document_no,
                "row_hash": row.row_hash,
            }
        )
    return valid_payload, errors
