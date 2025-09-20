from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db import IntegrityError
from django.test import TestCase

from core.models import Account, ActualExpense, CostCenter, ImportedFile
from core.services.importers import ParsedExpenseRow, validate_rows


class ExpenseImportTests(TestCase):
    def setUp(self):
        self.cost_center = CostCenter.objects.create(code="CC01", name="Centro 1")
        self.account = Account.objects.create(
            code="ACC01",
            name="Conta 1",
            classification=Account.EXPENSE,
        )
        User = get_user_model()
        self.user = User.objects.create(username="admin", is_staff=True)

    def test_validate_rows_missing_references(self):
        missing_cc = ParsedExpenseRow(
            date=date.today(),
            cost_center_code="CC99",
            account_code=self.account.code,
            amount=Decimal("100.00"),
            memo="",
            document_no="",
        )
        missing_account = ParsedExpenseRow(
            date=date.today(),
            cost_center_code=self.cost_center.code,
            account_code="ACC99",
            amount=Decimal("50.00"),
            memo="",
            document_no="",
        )
        valid, errors = validate_rows([missing_cc, missing_account])
        self.assertEqual(valid, [])
        self.assertIn("Centro de custo nao encontrado: CC99", errors)
        self.assertIn("Conta contabil nao encontrada: ACC99", errors)

    def test_validate_rows_success(self):
        row = ParsedExpenseRow(
            date=date.today(),
            cost_center_code=self.cost_center.code,
            account_code=self.account.code,
            amount=Decimal("50.00"),
            memo="",
            document_no="DOC1",
        )
        valid, errors = validate_rows([row])
        self.assertEqual(len(valid), 1)
        self.assertEqual(errors, [])
        self.assertEqual(valid[0]["cost_center_id"], self.cost_center.id)
        self.assertEqual(valid[0]["account_id"], self.account.id)

    def test_actual_expense_unique_per_source_hash(self):
        source = ImportedFile.objects.create(
            filename="teste.csv",
            uploaded_by=self.user,
            rows=1,
        )
        ActualExpense.objects.create(
            date=date.today(),
            cost_center=self.cost_center,
            account=self.account,
            amount=Decimal("10.00"),
            memo="",
            document_no="",
            source_file=source,
            original_row_hash="hash-1",
        )
        with self.assertRaises(IntegrityError):
            ActualExpense.objects.create(
                date=date.today(),
                cost_center=self.cost_center,
                account=self.account,
                amount=Decimal("10.00"),
                memo="",
                document_no="",
                source_file=source,
                original_row_hash="hash-1",
            )
