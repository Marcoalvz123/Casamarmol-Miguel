from odoo import models, fields

class SupportTicketQuickFilter(models.TransientModel):
    _name = 'support.ticket.quick.filter'
    _description = 'Filtro Rápido de Tickets'

    location_id = fields.Many2one('support.location', string='Sucursal')
    department_id = fields.Many2one('hr.department', string='Departamento')
    user_id = fields.Many2one('res.users', string='Técnico', domain="[('share', '=', False)]")
    date_from = fields.Date(string='Desde')
    date_to = fields.Date(string='Hasta')
    stage = fields.Selection([
        ('unassigned', 'Sin Asignar'), ('new', 'Nuevo'), ('in_progress', 'En Proceso'),
        ('validation', 'Validación'), ('reopened', 'Reabierto'), ('closed', 'Cerrado')
    ], string='Estado')

    def action_apply_filter(self):
        domain = []
        if self.location_id:
            domain.append(('location_id', '=', self.location_id.id))
        if self.department_id:
            domain.append(('department_id', '=', self.department_id.id))
        if self.user_id:
            domain.append(('user_id', '=', self.user_id.id))
        if self.date_from:
            domain.append(('date_received', '>=', self.date_from))
        if self.date_to:
            domain.append(('date_received', '<=', self.date_to))
        if self.stage:
            domain.append(('stage', '=', self.stage))

        return {
            'name': 'Tickets Filtrados',
            'type': 'ir.actions.act_window',
            'res_model': 'support.ticket',
            'view_mode': 'tree,form',
            'domain': domain,
            'target': 'current',
            'context': {'search_default_group_stage': 1}
        }