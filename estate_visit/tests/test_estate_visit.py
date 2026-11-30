from odoo import fields
from odoo.exceptions import UserError, ValidationError
from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged("post_install", "-at_install")
class TestEstateVisit(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.visitor = cls.env["res.partner"].create({"name": "Test Visitor"})
        cls.property = cls.env["estate.property"].create({
            "name": "Visit Property",
            "expected_price": 100000,
        })

    def _make_visit(self, **values):
        vals = {
            "property_id": self.property.id,
            "partner_id": self.visitor.id,
            "date_start": fields.Datetime.to_datetime("2026-12-01 16:00:00"),
            "duration": 1.5,
        }
        vals.update(values)
        return self.env["estate.property.visit"].create(vals)

    def test_date_stop_and_name(self):
        visit = self._make_visit()
        self.assertEqual(visit.date_stop, fields.Datetime.to_datetime("2026-12-01 17:30:00"))
        self.assertEqual(visit.name, "Visit Property - Test Visitor")

    def test_visit_count(self):
        self._make_visit()
        self._make_visit(duration=0.5)
        self.assertEqual(self.property.visit_count, 2)

    def test_done_and_cancel(self):
        visit = self._make_visit()
        visit.action_done()
        self.assertEqual(visit.state, "done")
        with self.assertRaises(UserError):
            visit.action_cancel()

        other = self._make_visit()
        other.action_cancel()
        self.assertEqual(other.state, "cancelled")
        with self.assertRaises(UserError):
            other.action_done()

    def test_cannot_visit_sold_property(self):
        offer = self.env["estate.property.offer"].create({
            "property_id": self.property.id,
            "partner_id": self.visitor.id,
            "price": 95000,
        })
        offer.action_accept()
        self.property.action_sold()
        with self.assertRaises(ValidationError):
            self._make_visit()
