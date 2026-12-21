import tempfile
import unittest
from pathlib import Path

from bank import Bank


class BankingInvariantsTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.bank = Bank(Path(self.directory.name) / "bank.json")

    def test_transfer_has_balanced_ledger_and_preserves_total(self):
        before_total = self.bank.total_system_funds_paise()
        before_transactions = len(self.bank.transactions)
        transfer = self.bank.transfer("ACC-1001", "ACC-1003", 100)
        debit, credit = self.bank.transactions[before_transactions:]

        self.assertEqual(self.bank.total_system_funds_paise(), before_total)
        self.assertEqual((debit.type, credit.type), ("debit", "credit"))
        self.assertEqual((debit.amountPaise, credit.amountPaise), (100, 100))
        self.assertEqual(debit.transferId, transfer.transferId)
        self.assertEqual(credit.transferId, transfer.transferId)

    def test_overdraft_is_blocked_without_permission(self):
        source = self.bank.get_account("ACC-1001")
        before_total = self.bank.total_system_funds_paise()
        before_transactions = len(self.bank.transactions)

        with self.assertRaises(ValueError):
            self.bank.transfer(source.accountId, "ACC-1003", source.balancePaise + 1)

        self.assertEqual(self.bank.total_system_funds_paise(), before_total)
        self.assertEqual(len(self.bank.transactions), before_transactions)


if __name__ == "__main__":
    unittest.main()
