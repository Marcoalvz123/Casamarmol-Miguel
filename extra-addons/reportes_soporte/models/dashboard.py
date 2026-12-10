from odoo import models, api
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta

class SupportDashboard(models.TransientModel):
    _name = 'support.dashboard'
    _description = 'Dashboard Personalizado de Soporte'

    @api.model
    def get_dashboard_data(self, filters=None):
        # 1. Manejo de Fechas
        today = datetime.today()
        if filters and filters.get('date_from') and filters.get('date_to'):
            date_from = datetime.strptime(filters['date_from'], '%Y-%m-%d')
            date_to = datetime.strptime(filters['date_to'], '%Y-%m-%d') + timedelta(days=1)
            # Calcular el período anterior de la misma duración
            delta = date_to - date_from
            prev_date_from = date_from - delta
            prev_date_to = date_from
        else:
            # Si no hay fechas, por defecto: Este mes vs Mes pasado
            date_from = today.replace(day=1, hour=0, minute=0, second=0)
            date_to = today + timedelta(days=1)
            prev_date_from = date_from - relativedelta(months=1)
            prev_date_to = date_from

        domain = [('date_received', '>=', date_from), ('date_received', '<=', date_to)]
        prev_domain = [('date_received', '>=', prev_date_from), ('date_received', '<', prev_date_to)]

        if filters:
            if filters.get('location_id'):
                domain.append(('location_id', '=', int(filters['location_id'])))
                prev_domain.append(('location_id', '=', int(filters['location_id'])))
            if filters.get('category_id'):
                domain.append(('category_id', '=', int(filters['category_id'])))
                prev_domain.append(('category_id', '=', int(filters['category_id'])))
            if filters.get('stage'):
                domain.append(('stage', '=', filters['stage']))
                prev_domain.append(('stage', '=', filters['stage']))

        # Función auxiliar para calcular KPIs y su variación
        def calc_kpis(dom):
            total = self.env['support.ticket'].search_count(dom)
            open_t = self.env['support.ticket'].search_count(dom + [('stage', '!=', 'closed')])
            closed = self.env['support.ticket'].search_count(dom + [('stage', '=', 'closed')])
            sla = self.env['support.ticket'].search_count(dom + [('sla_breached', '=', True)])
            return {'total': total, 'open': open_t, 'closed': closed, 'sla_breached': sla}

        current_kpis = calc_kpis(domain)
        prev_kpis = calc_kpis(prev_domain)

        # Calcular porcentajes de cambio
        changes = {}
        for key in current_kpis:
            prev_val = prev_kpis[key]
            curr_val = current_kpis[key]
            if prev_val > 0:
                changes[key] = round(((curr_val - prev_val) / prev_val) * 100, 1)
            else:
                changes[key] = 100.0 if curr_val > 0 else 0.0

        # 2. Gráfica de Línea (Tickets Creados vs Cerrados por mes)
        # Nota: Agrupamos los creados por date_received y los cerrados por date_closed
        tickets_created = self.env['support.ticket'].read_group(
            domain, ['date_received'], ['date_received:month']
        )
        tickets_closed = self.env['support.ticket'].read_group(
            domain + [('stage', '=', 'closed')], ['date_closed'], ['date_closed:month']
        )
        
        # Unificar meses para la gráfica
        months_dict = {}
        for g in tickets_created:
            if g['date_received:month']:
                months_dict[g['date_received:month']] = {'created': g['date_received_count'], 'closed': 0}
        for g in tickets_closed:
            if g['date_closed:month']:
                month = g['date_closed:month']
                if month in months_dict:
                    months_dict[month]['closed'] = g['date_closed_count']
                else:
                    months_dict[month] = {'created': 0, 'closed': g['date_closed_count']}

        # Ordenar meses (esto es un poco complejo por el formato string de Odoo, usaremos el orden de llegada por ahora)
        sorted_months = sorted(months_dict.keys())
        line_labels = sorted_months
        line_created = [months_dict[m]['created'] for m in sorted_months]
        line_closed = [months_dict[m]['closed'] for m in sorted_months]

        # 3. Gráfica de Torta (Tickets por Estado)
        tickets_by_stage = self.env['support.ticket'].read_group(
            domain, ['stage'], ['stage']
        )
        stage_labels = []
        stage_data = []
        stage_mapping = {
            'unassigned': 'Sin Asignar', 'new': 'Nuevo', 'in_progress': 'En Proceso',
            'validation': 'Validación', 'reopened': 'Reabierto', 'closed': 'Cerrado'
        }
        for group in tickets_by_stage:
            if group['stage']:
                stage_labels.append(stage_mapping.get(group['stage'], group['stage']))
                stage_data.append(group['stage_count'])

        return {
            'kpis': current_kpis,
            'changes': changes,
            'charts': {
                'line': {'labels': line_labels, 'created': line_created, 'closed': line_closed},
                'pie': {'labels': stage_labels, 'data': stage_data},
            }
        }