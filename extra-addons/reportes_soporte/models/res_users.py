from odoo import fields, models

class ResUsers(models.Model):
    _inherit = 'res.users'
    
    location_id = fields.Many2one('support.location', string='Sucursal Asignada', help="Sucursal por defecto para la creación de tickets.")