from odoo import fields, models


class CrmLead(models.Model):
    _inherit = "crm.lead"

    estate_offer_id = fields.Many2one(
        "estate.property.offer", string="Real Estate Offer", readonly=True, ondelete="set null"
    )
    estate_property_id = fields.Many2one(
        related="estate_offer_id.property_id", string="Real Estate Property", store=True
    )
