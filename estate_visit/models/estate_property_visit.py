from datetime import timedelta

from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError


class EstatePropertyVisit(models.Model):
    _name = "estate.property.visit"
    _description = "Real Estate Property Visit"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "date_start desc"

    _check_duration = models.Constraint(
        "CHECK(duration > 0)",
        "The visit duration must be positive.",
    )

    name = fields.Char(string="Visit", compute="_compute_name", store=True)
    property_id = fields.Many2one(
        "estate.property", string="Property", required=True, ondelete="cascade", tracking=True
    )
    partner_id = fields.Many2one("res.partner", string="Visitor", required=True, tracking=True)
    user_id = fields.Many2one(
        "res.users", string="Agent", default=lambda self: self.env.user, tracking=True
    )
    date_start = fields.Datetime(
        string="Start", required=True, default=fields.Datetime.now, tracking=True
    )
    duration = fields.Float(string="Duration (hours)", default=1.0)
    date_stop = fields.Datetime(string="End", compute="_compute_date_stop", store=True)
    state = fields.Selection(
        selection=[
            ("planned", "Planned"),
            ("done", "Done"),
            ("cancelled", "Cancelled"),
        ],
        string="Status",
        required=True,
        default="planned",
        copy=False,
        tracking=True,
    )
    notes = fields.Text()

    # Campos calculados
    @api.depends("property_id.name", "partner_id.name")
    def _compute_name(self):
        for visit in self:
            visit.name = f"{visit.property_id.name or ''} - {visit.partner_id.name or ''}"

    @api.depends("date_start", "duration")
    def _compute_date_stop(self):
        for visit in self:
            if visit.date_start:
                visit.date_stop = visit.date_start + timedelta(hours=visit.duration or 0.0)
            else:
                visit.date_stop = False

    # Restricciones
    @api.constrains("property_id")
    def _check_property_available(self):
        for visit in self:
            if visit.property_id.state in ("sold", "cancelled"):
                raise ValidationError(self.env._(
                    "Visits cannot be scheduled for sold or cancelled properties."
                ))

    # Botones
    def action_done(self):
        for visit in self:
            if visit.state == "cancelled":
                raise UserError(self.env._("Cancelled visits cannot be marked as done."))
            visit.state = "done"
        return True

    def action_cancel(self):
        for visit in self:
            if visit.state == "done":
                raise UserError(self.env._("Done visits cannot be cancelled."))
            visit.state = "cancelled"
        return True
