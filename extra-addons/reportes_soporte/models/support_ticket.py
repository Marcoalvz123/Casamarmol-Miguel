import logging
from datetime import timedelta
from odoo import api, fields, models
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)

class SupportTicket(models.Model):
    _name = 'support.ticket'
    _description = 'Ticket de Soporte'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc, id desc'

    user_is_manager = fields.Boolean(compute='_compute_user_roles')
    user_is_technician = fields.Boolean(compute='_compute_user_roles')
    is_requester = fields.Boolean(compute='_compute_is_requester')
    is_created_by_tech = fields.Boolean(string='Creado por Técnico', default=False)

    def _default_location_id(self):
        try:
            return self.env.user.location_id
        except Exception:
            return False

    @api.depends_context('uid')
    def _compute_user_roles(self):
        is_manager = self.env.user.has_group('reportes_soporte.group_support_ticket_manager')
        is_tech = self.env.user.has_group('reportes_soporte.group_support_ticket_technician')
        for rec in self:
            rec.user_is_manager = is_manager
            rec.user_is_technician = is_tech

    @api.depends('requester_id')
    @api.depends_context('uid')
    def _compute_is_requester(self):
        for rec in self:
            rec.is_requester = bool(rec.requester_id and rec.requester_id.id == self.env.user.id)

    name = fields.Char(string='Ticket', readonly=True, copy=False, default='Nuevo')
    code = fields.Char(string='Código', readonly=True, copy=False, default='Nuevo')
    requester_id = fields.Many2one('res.users', string='Solicitante', required=True, default=lambda self: self.env.user, tracking=True)
    
    department_id = fields.Many2one('hr.department', string='Departamento', tracking=True, default=lambda self: self.env.user.department_id, required=True)
    location_id = fields.Many2one('support.location', string='Sucursal', tracking=True, required=True, default=_default_location_id)
    team_id = fields.Many2one('crm.team', string='Equipo de Ventas', tracking=True, default=lambda self: self.env.user.sale_team_id)
    
    system_id = fields.Selection([
        ('odoo', 'Odoo 17'),
        ('profit', 'Profit'),
        ('otro', 'Otro'),
    ], string='Sistema Afectado', default='odoo', tracking=True)
    
    category_id = fields.Many2one('support.category', string='Categoría', tracking=True, required=True)
    
    priority = fields.Selection([
        ('0', 'Baja'), ('1', 'Media'), ('2', 'Alta'), ('3', 'Crítica')
    ], string='Prioridad', default='1', tracking=True)
    
    stage = fields.Selection([
        ('unassigned', 'Sin Asignar'), 
        ('new', 'Nuevo'), 
        ('in_progress', 'En Proceso'),
        ('validation', 'Validación'), 
        ('reopened', 'Reabierto'), 
        ('tech_created', 'Creado por Técnico (Pendiente)'),
        ('closed', 'Cerrado')
    ], string='Estado', default='unassigned', required=True, tracking=True)
    
    user_id = fields.Many2one('res.users', string='Responsable / Técnico', tracking=True)
    description = fields.Text(string='Descripción de la Incidencia', required=True)
    other_reason = fields.Text(string='Detalle del motivo', tracking=True)
    
    date_received = fields.Datetime(string='Fecha/Hora de Recepción', default=fields.Datetime.now, readonly=True)
    date_start = fields.Datetime(string='Inicio de Atención', readonly=True, copy=False)
    date_solution = fields.Datetime(string='Propuesta de Solución', readonly=True, copy=False)
    date_closed = fields.Datetime(string='Cierre Definitivo', readonly=True, copy=False)
    sla_target_hours = fields.Float(string='Objetivo SLA (h)', default=6.0)
    resolution_hours = fields.Float(string='Horas de Resolución', compute='_compute_resolution_hours', store=True)
    
    sla_breached = fields.Boolean(string='SLA Incumplido', compute='_compute_sla_breached', store=True)
    sla_status = fields.Selection([
        ('cumplido', 'Cumplido'),
        ('incumplido', 'Incumplido')
    ], string="Estado SLA", compute="_compute_sla_status", store=True)
    
    reminder_sent = fields.Boolean(string='Recordatorio Enviado', default=False)
    timeout_reminder_sent = fields.Boolean(string='Alerta de Tiempo de Lectura Enviada', default=False)
    
    close_type = fields.Selection([
        ('manual', 'Cerrado Manualmente'),
        ('auto_48h', 'Cerrado Automáticamente (48h)'),
    ], string='Tipo de Cierre', tracking=True)

    solution_type = fields.Selection([
        ('desarrollo', 'Desarrollo / Ajuste de Código'),
        ('configuracion', 'Configuración / Parametrización'),
        ('ajuste_manual', 'Ajuste Manual / Operativo'),
        ('hardware', 'Soporte Técnico / Hardware'),
        ('orientacion', 'Orientación al Usuario'),
        ('escalado', 'Escalado a Proveedor / Tercero')
    ], string='Tipo de Solución', tracking=True)
    
    solution_description = fields.Text(string='Detalle de la Solución', tracking=True)

    attachment_ids = fields.One2many('support.ticket.attachment', 'ticket_id', string='Adjuntos del Problema', domain=[('attachment_type', '=', 'problem')])
    solution_attachment_ids = fields.One2many('support.ticket.attachment', 'ticket_id', string='Adjuntos de la Solución', domain=[('attachment_type', '=', 'solution')])
    
    attachment_count = fields.Integer(string='N° Adjuntos', compute='_compute_attachment_count')
    has_attachments = fields.Boolean(string='Tiene Adjuntos', compute='_compute_has_attachments', store=True)

    def _get_priority_for_category(self, category_id):
        if not category_id:
            return '1'
        name = category_id.name.lower()
        if 'hardware' in name or 'redes' in name or 'impresora' in name:
            return '2'
        return '1'

    @api.onchange('department_id')
    def _onchange_department_id(self):
        if self.department_id:
            if not self.department_id.has_system:
                self.system_id = False
            else:
                self.system_id = 'odoo'

    @api.onchange('category_id')
    def _onchange_category_id(self):
        if self.category_id:
            self.priority = self._get_priority_for_category(self.category_id)
            if not self.category_id.is_other:
                self.other_reason = False

    @api.depends('date_received', 'date_closed')
    def _compute_resolution_hours(self):
        for rec in self:
            if rec.date_received and rec.date_closed:
                delta = rec.date_closed - rec.date_received
                rec.resolution_hours = delta.total_seconds() / 3600.0
            else:
                rec.resolution_hours = 0.0

    @api.depends('date_received', 'date_closed', 'sla_target_hours')
    def _compute_sla_breached(self):
        now = fields.Datetime.now()
        for rec in self:
            if not rec.date_received or not rec.sla_target_hours:
                rec.sla_breached = False
                continue
            end_time = rec.date_closed or now
            hours = (end_time - rec.date_received).total_seconds() / 3600.0
            rec.sla_breached = hours > rec.sla_target_hours

    @api.depends('sla_breached')
    def _compute_sla_status(self):
        for rec in self:
            rec.sla_status = 'incumplido' if rec.sla_breached else 'cumplido'

    @api.depends('attachment_ids', 'solution_attachment_ids')
    def _compute_attachment_count(self):
        for rec in self:
            rec.attachment_count = len(rec.attachment_ids) + len(rec.solution_attachment_ids)
            
    @api.depends('attachment_count')
    def _compute_has_attachments(self):
        for rec in self:
            rec.has_attachments = rec.attachment_count > 0

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('category_id'):
                cat = self.env['support.category'].browse(vals['category_id'])
                vals['priority'] = self._get_priority_for_category(cat)
            
            if not vals.get('team_id') and self.env.user.sale_team_id:
                vals['team_id'] = self.env.user.sale_team_id.id
                
            # SI SE MARCA LA CASILLA (SIN IMPORTAR SI ES TÉCNICO O ADMIN)
            if vals.get('is_created_by_tech'):
                vals['user_id'] = self.env.user.id
                vals['stage'] = 'tech_created'
                vals['date_solution'] = fields.Datetime.now()

        tickets = super().create(vals_list)
        for ticket in tickets:
            if not ticket.code or ticket.code == 'Nuevo':
                ticket.code = self.env['ir.sequence'].next_by_code('support.ticket.sequence') or 'TCK-001'
                ticket.name = ticket.code
            
            if not ticket.is_created_by_tech:
                if ticket.category_id and ticket.category_id.is_other:
                    ticket.stage = 'unassigned'
                else:
                    ticket._assign_available_technician()
        return tickets

    def action_manager_approve_tech(self):
        for rec in self:
            rec.write({'stage': 'closed', 'close_type': 'manual', 'date_closed': fields.Datetime.now()})
            rec.message_post(body='El Manager ha revisado y APROBADO la solución del técnico. Ticket cerrado.')
        return True

    def action_manager_reject_tech(self):
        for rec in self:
            rec.write({'stage': 'in_progress'})
            rec.message_post(body='El Manager ha RECHAZADO la solución del técnico. El ticket vuelve a En Proceso.')
        return True

    def _assign_available_technician(self):
        if self.user_id:
            return
        technicians = self.env.ref('reportes_soporte.group_support_ticket_technician').users
        if not technicians:
            return
        least_busy_tech = None
        min_tickets = float('inf')
        for tech in technicians:
            open_tickets = self.search_count([('user_id', '=', tech.id), ('stage', 'not in', ['closed', 'validation'])])
            if open_tickets < min_tickets:
                min_tickets = open_tickets
                least_busy_tech = tech
        if least_busy_tech:
            self.write({'user_id': least_busy_tech.id, 'stage': 'new'})

    def action_manager_assign(self):
        for rec in self:
            if not rec.user_id:
                raise UserError('Debe seleccionar un técnico antes de asignar.')
            rec.write({'stage': 'new'})
            rec.message_post(body=f'El Responsable asignó este ticket a {rec.user_id.name}.')
        return True
    def action_manager_reject(self):
        for rec in self:
            rec.write({'stage': 'closed', 'close_type': 'manual', 'date_closed': fields.Datetime.now()})
            rec.message_post(body='El Responsable ha rechazado el ticket.')
        return True
    def action_manager_close(self):
        for rec in self:
            rec.write({'stage': 'closed', 'close_type': 'manual', 'date_closed': fields.Datetime.now()})
            rec.message_post(body='El Responsable ha cerrado el ticket manualmente.')
        return True
    def action_start_reading(self):
        for rec in self:
            rec.write({'stage': 'in_progress', 'date_start': fields.Datetime.now()})
            rec.message_post(body='El técnico ha comenzado a leer el ticket.')
        return True
    def action_finish_diagnosis(self):
        self.ensure_one()
        return {'name': 'Registrar Solución', 'type': 'ir.actions.act_window', 'res_model': 'support.ticket.solution.wizard', 'view_mode': 'form', 'target': 'new', 'context': {'default_ticket_id': self.id}}
    def action_user_accept(self):
        for rec in self:
            rec.write({'stage': 'closed', 'close_type': 'manual', 'date_closed': fields.Datetime.now()})
            rec.message_post(body='El usuario aceptó la solución. Ticket cerrado.')
        return True
    def action_user_reject(self):
        for rec in self:
            rec.write({'stage': 'reopened', 'date_solution': False, 'reminder_sent': False})
            rec.message_post(body='El usuario rechazó la solución. Ticket reabierto.')
        return True
    def action_reopen(self):
        for rec in self:
            new_stage = 'unassigned' if rec.category_id.is_other else 'new'
            rec.write({'stage': new_stage, 'date_closed': False, 'close_type': False})
            rec.message_post(body='El usuario ha reabierto el ticket.')
        return True

    @api.model
    def _cron_reminder_24h(self):
        limit = fields.Datetime.now() - timedelta(minutes=5)
        tickets = self.search([('stage', '=', 'validation'), ('date_solution', '<', limit), ('reminder_sent', '=', False)])
        for ticket in tickets:
            ticket.message_post(body="⏰ Recordatorio: Han pasado 5 minutos. El ticket se cerrará en 5 minutos.")
            ticket.reminder_sent = True

    @api.model
    def _cron_auto_close_tickets(self):
        limit = fields.Datetime.now() - timedelta(minutes=10)
        tickets = self.search([('stage', '=', 'validation'), ('date_solution', '<', limit), ('close_type', '=', False)])
        for ticket in tickets:
            ticket.write({'stage': 'closed', 'close_type': 'auto_48h', 'date_closed': fields.Datetime.now()})
            ticket.message_post(body="🔒 Cierre automático: El ticket se ha cerrado tras 10 minutos sin respuesta.")

    @api.model
    def _cron_check_reading_timeout(self):
        limit_time = fields.Datetime.now() - timedelta(minutes=5) 
        tickets = self.search([('stage', '=', 'in_progress'), ('date_start', '<=', limit_time), ('timeout_reminder_sent', '=', False)])
        for ticket in tickets:
            if ticket.user_id:
                ticket.message_post(body=f"⚠️ Alerta de Tiempo: Hola {ticket.user_id.name}, han pasado más de 5 minutos leyendo el ticket.")
                ticket.activity_schedule('mail.mail_activity_data_todo', user_id=ticket.user_id.id, note="¡Atención! Llevas más de 5 minutos en este ticket.")
                self.env['support.technician.delay'].create({'technician_id': ticket.user_id.id, 'ticket_id': ticket.id, 'delay_reason': 'Exceso de tiempo (más de 5 min)'})
                ticket.timeout_reminder_sent = True