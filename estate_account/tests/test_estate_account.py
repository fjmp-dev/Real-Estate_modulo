from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged("post_install", "-at_install")
class TestEstateAccount(TransactionCase):

    def test_invoice_created_when_sold(self):
        buyer = self.env["res.partner"].create({"name": "Invoice Buyer"})
        prop = self.env["estate.property"].create({
            "name": "Invoice Property",
            "expected_price": 100000,
        })
        offer = self.env["estate.property.offer"].create({
            "property_id": prop.id,
            "partner_id": buyer.id,
            "price": 100000,
        })
        offer.action_accept()
        prop.action_sold()

        invoice = self.env["account.move"].search([
            ("partner_id", "=", buyer.id),
            ("move_type", "=", "out_invoice"),
        ])
        self.assertEqual(len(invoice), 1)
        self.assertEqual(len(invoice.invoice_line_ids), 2)
        # 6% de 100,000 = 6,000 + 100 de gastos = 6,100
        self.assertAlmostEqual(invoice.amount_untaxed, 6100.0)
