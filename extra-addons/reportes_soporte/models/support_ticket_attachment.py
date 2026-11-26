from odoo import api, fields, models

class SupportTicketAttachment(models.Model):
    _name = 'support.ticket.attachment'
    _description = 'Adjunto del Ticket de Soporte'
    _order = 'create_date desc'

    ticket_id = fields.Many2one('support.ticket', string='Ticket', required=True, ondelete='cascade', index=True)
    name = fields.Char(string='Nombre', required=True)
    file = fields.Binary(string='Archivo', required=True, attachment=True)
    file_name = fields.Char(string='Nombre del archivo')
    uploaded_by = fields.Many2one('res.users', string='Subido por', default=lambda self: self.env.user, readonly=True)
    upload_date = fields.Datetime(string='Fecha de subida', default=fields.Datetime.now, readonly=True)
    mimetype = fields.Char(string='Tipo MIME')
    is_image = fields.Boolean(string='Es imagen', compute='_compute_is_image', store=True)
    
    # NUEVO CAMPO: Diferencia si la foto es del problema o de la solución
    attachment_type = fields.Selection([
        ('problem', 'Problema'),
        ('solution', 'Solución')
    ], string='Tipo de Adjunto', default='problem', required=True)

    @api.depends('mimetype')
    def _compute_is_image(self):
        for rec in self:
            rec.is_image = bool(rec.mimetype and rec.mimetype.startswith('image/'))