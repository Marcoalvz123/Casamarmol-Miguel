from odoo import models

class ResUsers(models.Model):
    _inherit = 'res.users'
    
    # Odoo ya incluye el campo nativo sale_team_id (Equipo de Ventas)
    # No necesitamos declarar nada extra aquí.