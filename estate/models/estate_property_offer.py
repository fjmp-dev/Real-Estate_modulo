from odoo import api, fields, models
from odoo.exceptions import UserError


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Real Estate Property Offer"
    _order = "price desc"

    _check_price = models.Constraint(
        "CHECK(price > 0)",
        "The offer price must be strictly positive.",
    )

    price = fields.Float()
    status = fields.Selection(
        selection=[
            ('accepted', 'Accepted'),
            ('refused', 'Refused'),
        ],
        copy=False,
    )
    partner_id = fields.Many2one("res.partner", string="Partner", required=True)
    property_id = fields.Many2one("estate.property", required=True)
    property_type_id = fields.Many2one(
        related="property_id.property_type_id", store=True
    )
    validity = fields.Integer(string="Validity (days)", default=7)
    date_deadline = fields.Date(
        string="Deadline",
        compute="_compute_date_deadline",
        inverse="_inverse_date_deadline",
    )

    def _start_date(self):
        # Fecha de creación de la oferta; si aún no se guarda, hoy
        self.ensure_one()
        if self.create_date:
            return fields.Date.context_today(self, self.create_date)
        return fields.Date.context_today(self)

    @api.depends("create_date", "validity")
    def _compute_date_deadline(self):
        for offer in self:
            offer.date_deadline = fields.Date.add(offer._start_date(), days=offer.validity)

    def _inverse_date_deadline(self):
        for offer in self:
            if offer.date_deadline:
                offer.validity = (offer.date_deadline - offer._start_date()).days

    # Botones
    def action_accept(self):
        for offer in self:
            other_accepted = offer.property_id.offer_ids.filtered(
                lambda o: o.status == "accepted" and o != offer
            )
            if other_accepted:
                raise UserError(self.env._("Only one offer can be accepted for a given property."))
            offer.status = "accepted"
            offer.property_id.write({
                "selling_price": offer.price,
                "buyer_id": offer.partner_id.id,
                "state": "offer_accepted",
            })
        return True

    def action_refuse(self):
        for offer in self:
            offer.status = "refused"
        return True
