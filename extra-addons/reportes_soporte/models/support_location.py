from odoo import api, fields, models

class SupportLocation(models.Model):
    _name = 'support.location'
    _description = 'Sucursal / Ubicación'

    name = fields.Char(string='Nombre', required=True)
    code = fields.Char(string='Código', readonly=True, copy=False, default='Nuevo')
    type = fields.Selection([
        ('tienda', 'Tienda'),
        ('depot', 'Depot / Almacén'),
        ('planta', 'Planta'),
        ('taller', 'Taller'),
        ('oficina', 'Oficina Administrativa'),
        ('otro', 'Otro'),
    ], string='Tipo', required=True, default='tienda')
    active = fields.Boolean(string='Activo', default=True)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('code') or vals.get('code') == 'Nuevo':
                vals['code'] = self.env['ir.sequence'].next_by_code('support.location.sequence') or 'LOC-001'
        return super().create(vals_list)