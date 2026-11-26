from odoo import fields, models

class SupportCategory(models.Model):
    _name = 'support.category'
    _description = 'Categoría de Incidencia'
    _order = 'name'

    name = fields.Char(string='Nombre', required=True)
    department_ids = fields.Many2many(
        'hr.department', 
        string='Departamentos Aplicables',
        help="Seleccione los departamentos que pueden usar esta categoría."
    )
    is_other = fields.Boolean(string='¿Es categoría "Otros"?', default=False, help="Marque si esta categoría requiere que el usuario escriba un motivo.")