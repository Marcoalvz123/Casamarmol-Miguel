from odoo import models

class SupportDashboardWizard(models.TransientModel):
    _name = 'support.dashboard.wizard'
    _description = 'Panel de Control de Métricas'

    def action_view_dias(self):
        return self._get_action('Tickets por Día', 'day', 'date_received')
        
    def action_view_semanas(self):
        return self._get_action('Tickets por Semana', 'week', 'date_received')
        
    def action_view_meses(self):
        return self._get_action('Tickets por Mes', 'month', 'date_received')
        
    def action_view_anios(self):
        return self._get_action('Tickets por Año', 'year', 'date_received')

    def action_view_sucursal(self):
        return self._get_action('Tickets por Sucursal', None, 'location_id')
        
    def action_view_depto(self):
        return self._get_action('Tickets por Departamento', None, 'department_id')
        
    def action_view_tecnico(self):
        return self._get_action('Tickets por Técnico', None, 'user_id')
        
    def action_view_sla(self):
        return self._get_action('Cumplimiento de SLA', None, 'sla_breached')
        
    def action_view_categoria(self):
        return self._get_action('Tickets por Categoría', None, 'category_id')

    def _get_action(self, name, interval, field):
        context = {}
        if interval:
            context['group_by'] = f'{field}:{interval}'
        else:
            context['group_by'] = field
            
        return {
            'name': name,
            'type': 'ir.actions.act_window',
            'res_model': 'support.ticket',
            'view_mode': 'graph,pivot',
            'target': 'current',
            'context': context,
            'domain': [],
        }