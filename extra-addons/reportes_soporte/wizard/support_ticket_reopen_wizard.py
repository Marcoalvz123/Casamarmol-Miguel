from odoo import models, fields, api

class SupportTicketReopenWizard(models.TransientModel):
    _name = 'support.ticket.reopen.wizard'
    _description = 'Asistente para Reabrir Ticket'

    ticket_id = fields.Many2one('support.ticket', string='Ticket', required=True)
    reason = fields.Text(string='¿Qué sucede ahora con el reporte?', required=True)
    attachment_ids = fields.Many2many('ir.attachment', string='Nuevos Adjuntos')

    def action_confirm(self):
        self.ensure_one()
        
        # 1. Publicar mensaje en el historial (Chatter) con los adjuntos
        msg = f"<strong>⚠️ Reapertura de Ticket:</strong><br/>{self.reason}"
        self.ticket_id.message_post(body=msg, attachment_ids=self.attachment_ids.ids)
        
        # 2. Determinar a qué estado vuelve
        new_stage = 'unassigned' if self.ticket_id.category_id.is_other else 'new'
        
        # 3. Limpiar la solución anterior y devolver el ticket a la bandeja del técnico
        self.ticket_id.write({
            'stage': new_stage,
            'date_closed': False,
            'close_type': False,
            'date_solution': False,
            'solution_type': False,
            'solution_description': False,
            'reminder_sent': False,
            'timeout_reminder_sent': False,
        })
        
        return {'type': 'ir.actions.act_window_close'}