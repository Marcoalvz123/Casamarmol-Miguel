from odoo import models, fields

class SupportTicketCloseWizard(models.TransientModel):
    _name = 'support.ticket.close.wizard'
    _description = 'Confirmar salida del ticket'

    ticket_id = fields.Many2one('support.ticket', string='Ticket')

    def action_confirm(self):
        # Retornamos la acción para ir a la lista de "Mis tickets"
        # Al tener target='main', se cerrará la ventana del wizard, se cerrará el ticket
        # y se abrirá la vista de lista en el panel principal.
        return {
            'type': 'ir.actions.act_window',
            'name': 'Mis tickets',
            'res_model': 'support.ticket',
            'view_mode': 'tree,form',
            'target': 'main',
            'domain': [('requester_id', '=', self.env.user.id)]
        }

    def action_cancel(self):
        # Si el usuario decide seguir editando, solo cerramos el wizard y lo dejamos en el ticket
        return {'type': 'ir.actions.act_window_close'}