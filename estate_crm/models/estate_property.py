from odoo import api, fields, models


class EstateProperty(models.Model):
    _inherit = "estate.property"

    lead_count = fields.Integer(
        string="Number of Opportunities", compute="_compute_lead_count"
    )

    @api.depends("offer_ids.lead_id")
    def _compute_lead_count(self):
        for record in self:
            record.lead_count = len(record.offer_ids.lead_id)

    def action_view_leads(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": self.env._("Opportunities"),
            "res_model": "crm.lead",
            "view_mode": "list,form",
            "views": [[False, "list"], [False, "form"]],
            "domain": [("id", "in", self.offer_ids.lead_id.ids)],
            # Incluye también las oportunidades perdidas (archivadas)
            "context": {"active_test": False},
        }
