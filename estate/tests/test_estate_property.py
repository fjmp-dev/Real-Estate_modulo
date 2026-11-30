from odoo.exceptions import UserError, ValidationError
from odoo.tests import Form, tagged
from odoo.tests.common import TransactionCase


@tagged("post_install", "-at_install")
class TestEstateProperty(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.buyer = cls.env["res.partner"].create({"name": "Test Buyer"})
        cls.property = cls.env["estate.property"].create({
            "name": "Test Property",
            "expected_price": 100000,
            "living_area": 100,
            "garden": True,
            "garden_area": 50,
        })

    def _make_offer(self, price, prop=None):
        return self.env["estate.property.offer"].create({
            "property_id": (prop or self.property).id,
            "partner_id": self.buyer.id,
            "price": price,
        })

    # --- Campos calculados ---
    def test_total_area(self):
        self.assertEqual(self.property.total_area, 150)

    def test_best_price(self):
        self._make_offer(90000)
        self._make_offer(95000)
        self.assertEqual(self.property.best_price, 95000)

    # --- Ofertas ---
    def test_offer_sets_state_offer_received(self):
        self._make_offer(90000)
        self.assertEqual(self.property.state, "offer_received")

    def test_offer_lower_than_best_raises(self):
        self._make_offer(95000)
        with self.assertRaises(UserError):
            self._make_offer(90000)

    def test_accept_offer_sets_buyer_and_price(self):
        self._make_offer(95000).action_accept()
        self.assertEqual(self.property.selling_price, 95000)
        self.assertEqual(self.property.buyer_id, self.buyer)
        self.assertEqual(self.property.state, "offer_accepted")

    def test_accept_below_90_percent_raises(self):
        offer = self._make_offer(80000)
        with self.assertRaises(ValidationError):
            offer.action_accept()

    # --- Vender y cancelar ---
    def test_cannot_sell_without_accepted_offer(self):
        with self.assertRaises(UserError):
            self.property.action_sold()

    def test_sell_with_accepted_offer(self):
        self._make_offer(95000).action_accept()
        self.property.action_sold()
        self.assertEqual(self.property.state, "sold")

    def test_cannot_offer_on_sold_property(self):
        self._make_offer(95000).action_accept()
        self.property.action_sold()
        with self.assertRaises(UserError):
            self._make_offer(99000)

    def test_cannot_cancel_sold_property(self):
        self._make_offer(95000).action_accept()
        self.property.action_sold()
        with self.assertRaises(UserError):
            self.property.action_cancel()

    # --- Borrado ---
    def test_cannot_delete_sold_property(self):
        self._make_offer(95000).action_accept()
        self.property.action_sold()
        with self.assertRaises(UserError):
            self.property.unlink()

    # --- Onchange del jardín (simula el formulario) ---
    def test_garden_onchange(self):
        with Form(self.env["estate.property"]) as form:
            form.name = "Form Property"
            form.expected_price = 1000
            form.garden = True
            self.assertEqual(form.garden_area, 10)
            self.assertEqual(form.garden_orientation, "north")
            form.garden = False
            self.assertEqual(form.garden_area, 0)
            self.assertFalse(form.garden_orientation)
