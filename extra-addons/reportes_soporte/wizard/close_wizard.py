from odoo import models, fields

class SupportTicketCloseWizard(models.TransientModel):
    _name = 'support.ticket.close.wizard'
    _description = 'Confirmar salida del ticket'

    ticket_id = fields.Many2one('support.ticket', string='Ticket')

    def action_confirm(self):
        # Si el ticket se acaba de crear a la fuerza al hacer clic en Salir, lo eliminamos.
        if self.ticket_id:
            self.ticket_id.unlink()
            
        # Volvemos a la lista de tickets
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'support.ticket',
            'view_mode': 'tree,form',
            'target': 'main',
        }

    def action_cancel(self):
        # Si el usuario cancela, solo cerramos el wizard y lo dejamos seguir editando
        return {'type': 'ir.actions.act_window_close'}