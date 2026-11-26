from odoo import api, fields, models
from odoo.exceptions import UserError

class SupportTicketSolutionWizard(models.TransientModel):
    _name = 'support.ticket.solution.wizard'
    _description = 'Asistente de Solución de Ticket'

    ticket_id = fields.Many2one('support.ticket', string='Ticket', required=True)
    
    # NUEVA LISTA DE TIPOS DE SOLUCIÓN
    solution_type = fields.Selection([
        ('desarrollo', 'Desarrollo / Ajuste de Código'),
        ('configuracion', 'Configuración / Parametrización'),
        ('ajuste_manual', 'Ajuste Manual / Operativo'),
        ('hardware', 'Soporte Técnico / Hardware'),
        ('orientacion', 'Orientación al Usuario'),
        ('escalado', 'Escalado a Proveedor / Tercero')
    ], string='Tipo de Solución', required=True)
    
    solution_description = fields.Text(string='Detalles de la Solución', required=False)
    attachment_ids = fields.Many2many('ir.attachment', string='Adjuntos de la Solución')

    def action_confirm(self):
        if self.ticket_id.stage != 'in_progress':
            raise UserError('Este ticket ya no se encuentra En Proceso, alguien más lo actualizó.')

        self.ticket_id.write({
            'stage': 'validation',
            'date_solution': fields.Datetime.now(),
            'solution_type': self.solution_type,
            'solution_description': self.solution_description,
        })
        
        for att in self.attachment_ids:
            self.env['support.ticket.attachment'].create({
                'ticket_id': self.ticket_id.id,
                'name': att.name,
                'file': att.datas, 
                'file_name': att.name,
                'mimetype': att.mimetype,
                'attachment_type': 'solution',
            })

        self.ticket_id.message_post(body='El técnico ha terminado el diagnóstico y adjuntado la solución.')
        return {'type': 'ir.actions.act_window_close'}