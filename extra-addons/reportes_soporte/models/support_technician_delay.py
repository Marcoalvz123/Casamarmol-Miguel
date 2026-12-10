from odoo import models, fields, api

class SupportTechnicianDelay(models.Model):
    _name = 'support.technician.delay'
    _description = 'Registro de Retrasos de Técnicos'
    _order = 'date_alert desc'

    technician_id = fields.Many2one('res.users', string='Técnico', required=True)
    ticket_id = fields.Many2one('support.ticket', string='Ticket', required=True)
    date_alert = fields.Datetime(string='Fecha de Alerta', default=fields.Datetime.now)
    delay_reason = fields.Char(string='Motivo del Retraso')
    
    time_taken = fields.Float(string='Tiempo Tomado (Horas)', compute='_compute_time_taken')

    @api.depends('date_alert', 'ticket_id.date_start')
    def _compute_time_taken(self):
        for rec in self:
            if rec.ticket_id.date_start and rec.date_alert:
                delta = rec.date_alert - rec.ticket_id.date_start
                rec.time_taken = delta.total_seconds() / 3600.0
            else:
                rec.time_taken = 0.0