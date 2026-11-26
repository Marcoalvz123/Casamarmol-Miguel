from odoo import fields, models

class HrDepartment(models.Model):
    _inherit = 'hr.department'

    has_system = fields.Boolean(
        string='Maneja Sistemas', 
        default=True, 
        help="Marque esta casilla si el departamento usa Odoo, Profit, etc."
    )