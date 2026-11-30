from odoo import api, fields, models
from odoo.exceptions import UserError
from odoo.tools.float_utils import float_compare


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
            offer.property_id.message_post(body=self.env._(
                "Offer of %(price)s from %(partner)s accepted.",
                price="{:,.2f}".format(offer.price), partner=offer.partner_id.name,
            ))
        return True

    def action_refuse(self):
        for offer in self:
            offer.status = "refused"
            offer.property_id.message_post(body=self.env._(
                "Offer of %(price)s from %(partner)s refused.",
                price="{:,.2f}".format(offer.price), partner=offer.partner_id.name,
            ))
        return True

    # Creación
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("property_id"):
                prop = self.env["estate.property"].browse(vals["property_id"])
                if prop.state == "sold":
                    raise UserError(self.env._("Cannot create an offer for a sold property."))
            if vals.get("property_id") and vals.get("price"):
                prop = self.env["estate.property"].browse(vals["property_id"])
                if prop.offer_ids:
                    best = max(prop.offer_ids.mapped("price"))
                    if float_compare(vals["price"], best, precision_digits=2) < 0:
                        raise UserError(self.env._(
                            "The offer must be higher than %s.", "{:,.2f}".format(best)
                        ))
        offers = super().create(vals_list)
        offers.property_id.filtered(lambda p: p.state == "new").write({"state": "offer_received"})
        return offers
