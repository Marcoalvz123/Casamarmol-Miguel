from odoo import models, fields

class ResPartner(models.Model):
    _inherit = 'res.partner'

    codigo_custom = fields.Char(string='Código Personalizado')