from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged("post_install", "-at_install")
class TestEstateCrm(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.buyer = cls.env["res.partner"].create({"name": "CRM Buyer"})
        cls.property = cls.env["estate.property"].create({
            "name": "CRM Property",
            "expected_price": 100000,
        })

    def _make_offer(self, price):
        return self.env["estate.property.offer"].create({
            "property_id": self.property.id,
            "partner_id": self.buyer.id,
            "price": price,
        })

    def test_offer_creates_opportunity(self):
        offer = self._make_offer(95000)
        lead = offer.lead_id
        self.assertTrue(lead)
        self.assertEqual(lead.type, "opportunity")
        self.assertEqual(lead.partner_id, self.buyer)
        self.assertEqual(lead.expected_revenue, 95000)
        self.assertEqual(lead.estate_property_id, self.property)

    def test_accept_marks_opportunity_won(self):
        offer = self._make_offer(95000)
        offer.action_accept()
        self.assertEqual(offer.lead_id.probability, 100)
        self.assertTrue(offer.lead_id.stage_id.is_won)

    def test_refuse_marks_opportunity_lost(self):
        offer = self._make_offer(95000)
        offer.action_refuse()
        self.assertFalse(offer.lead_id.active)

    def test_property_lead_count(self):
        self._make_offer(90000)
        self._make_offer(95000)
        self.assertEqual(self.property.lead_count, 2)
