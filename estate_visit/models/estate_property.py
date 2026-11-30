from odoo import api, fields, models


class EstateProperty(models.Model):
    _inherit = "estate.property"

    visit_ids = fields.One2many("estate.property.visit", "property_id", string="Visits")
    visit_count = fields.Integer(string="Number of Visits", compute="_compute_visit_count")

    @api.depends("visit_ids")
    def _compute_visit_count(self):
        for record in self:
            record.visit_count = len(record.visit_ids)

    def action_view_visits(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": self.env._("Visits"),
            "res_model": "estate.property.visit",
            "view_mode": "calendar,list,form",
            "views": [[False, "calendar"], [False, "list"], [False, "form"]],
            "domain": [("property_id", "=", self.id)],
            "context": {"default_property_id": self.id},
        }
