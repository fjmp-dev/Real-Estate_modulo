from odoo import Command, models


class EstateProperty(models.Model):
    _inherit = "estate.property"

    def action_sold(self):
        # Primero lo normal: validar y cambiar el estado a "Sold"
        res = super().action_sold()
        # Después: crear la factura de la comisión para el comprador
        for record in self:
            self.env["account.move"].create({
                "partner_id": record.buyer_id.id,
                "move_type": "out_invoice",
                "invoice_line_ids": [
                    Command.create({
                        "name": self.env._("Commission (6%%) - %s", record.name),
                        "quantity": 1,
                        "price_unit": record.selling_price * 0.06,
                    }),
                    Command.create({
                        "name": self.env._("Administrative fees"),
                        "quantity": 1,
                        "price_unit": 100.0,
                    }),
                ],
            })
        return res
