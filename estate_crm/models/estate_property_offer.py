from odoo import api, fields, models


class EstatePropertyOffer(models.Model):
    _inherit = "estate.property.offer"

    lead_id = fields.Many2one("crm.lead", string="Opportunity", readonly=True, copy=False)

    @api.model_create_multi
    def create(self, vals_list):
        # Primero lo normal: validar y crear las ofertas (lógica del módulo estate)
        offers = super().create(vals_list)
        # Después: una oportunidad en el CRM por cada oferta
        for offer in offers:
            prop = offer.property_id
            offer.lead_id = self.env["crm.lead"].create({
                "name": self.env._("Offer for %(property)s", property=prop.name),
                "type": "opportunity",
                "partner_id": offer.partner_id.id,
                "expected_revenue": offer.price,
                "user_id": prop.salesperson_id.id,
                "estate_offer_id": offer.id,
            })
        return offers

    def action_accept(self):
        res = super().action_accept()
        # La oportunidad de la oferta aceptada se marca como ganada
        self.lead_id.action_set_won()
        return res

    def action_refuse(self):
        res = super().action_refuse()
        # La oportunidad de la oferta rechazada se marca como perdida
        self.lead_id.action_set_lost()
        return res
