/** @odoo-module **/
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { Component, onWillStart, useState, onMounted, useRef, onWillUnmount } from "@odoo/owl";
import { loadJS } from "@web/core/assets";

export class SupportDashboard extends Component {
    setup() {
        this.orm = useService("orm");
        this.action = useService("action"); // SERVICIO PARA REDIRIGIR
        this.lineChartRef = useRef("lineChart");
        this.pieChartRef = useRef("pieChart");
        this.lineChartInstance = null;
        this.pieChartInstance = null;

        this.state = useState({
            kpis: { total: 0, open: 0, closed: 0, sla_breached: 0 },
            changes: { total: 0, open: 0, closed: 0, sla_breached: 0 },
            filters: { date_from: "", date_to: "", location_id: "", category_id: "", stage: "" },
            locations: [],
            categories: [],
        });

        onWillStart(async () => {
            await loadJS("/web/static/lib/Chart/Chart.js");
            await this.loadFilters();
            await this.loadData();
        });

        onMounted(() => {
            this.renderCharts();
        });

        onWillUnmount(() => {
            if (this.lineChartInstance) this.lineChartInstance.destroy();
            if (this.pieChartInstance) this.pieChartInstance.destroy();
        });
    }

    async loadFilters() {
        this.state.locations = await this.orm.searchRead("support.location", [], ["id", "name"]);
        this.state.categories = await this.orm.searchRead("support.category", [], ["id", "name"]);
    }

    async loadData() {
        const data = await this.orm.call("support.dashboard", "get_dashboard_data", [this.state.filters]);
        this.state.kpis = data.kpis;
        this.state.changes = data.changes;
        this.chartData = data.charts;

        if (this.lineChartInstance && this.pieChartInstance) {
            this.updateCharts(data.charts);
        }
    }

    renderCharts() {
        if (!this.chartData) return;
        const ChartLib = window.Chart;

        // Gráfica de Línea
        const ctxLine = this.lineChartRef.el.getContext("2d");
        this.lineChartInstance = new ChartLib(ctxLine, {
            type: "line",
            data: {
                labels: this.chartData.line.labels,
                datasets: [
                    {
                        label: "Tickets Creados",
                        data: this.chartData.line.created,
                        borderColor: "#017e84",
                        backgroundColor: "rgba(1, 126, 132, 0.1)",
                        fill: true,
                        tension: 0.4,
                        borderWidth: 3,
                    },
                    {
                        label: "Tickets Cerrados",
                        data: this.chartData.line.closed,
                        borderColor: "#28a745",
                        backgroundColor: "rgba(40, 167, 69, 0.1)",
                        fill: true,
                        tension: 0.4,
                        borderWidth: 3,
                    }
                ]
            },
            options: { responsive: true, maintainAspectRatio: false }
        });

        // Gráfica de Torta (CON CLICK INTERACTIVO)
        const ctxPie = this.pieChartRef.el.getContext("2d");
        this.pieChartInstance = new ChartLib(ctxPie, {
            type: "doughnut",
            data: {
                labels: this.chartData.pie.labels,
                datasets: [{
                    data: this.chartData.pie.data,
                    backgroundColor: ["#6c757d", "#007bff", "#ffc107", "#17a2b8", "#dc3545", "#28a745"],
                    borderWidth: 1
                }]
            },
            options: { 
                responsive: true, 
                maintainAspectRatio: false, 
                cutout: '60%',
                onClick: (event, elements) => {
                    if (elements.length > 0) {
                        const index = elements[0].index;
                        const stageLabel = this.chartData.pie.labels[index];
                        this.openFilteredTickets(stageLabel);
                    }
                }
            }
        });
    }

    updateCharts(charts) {
        this.lineChartInstance.data.labels = charts.line.labels;
        this.lineChartInstance.data.datasets[0].data = charts.line.created;
        this.lineChartInstance.data.datasets[1].data = charts.line.closed;
        this.lineChartInstance.update();

        this.pieChartInstance.data.labels = charts.pie.labels;
        this.pieChartInstance.data.datasets[0].data = charts.pie.data;
        this.pieChartInstance.update();
    }

    openFilteredTickets(stageLabel) {
        const stageMap = {
            'Sin Asignar': 'unassigned', 'Nuevo': 'new', 'En Proceso': 'in_progress',
            'Validación': 'validation', 'Reabierto': 'reopened', 'Cerrado': 'closed'
        };
        const stageValue = stageMap[stageLabel];
        if (!stageValue) return;

        // Redirigir a la vista nativa de Odoo filtrada
        this.action.doAction({
            type: 'ir.actions.act_window',
            name: `Tickets en estado: ${stageLabel}`,
            res_model: 'support.ticket',
            views: [[false, 'list'], [false, 'form']],
            domain: [['stage', '=', stageValue]],
            target: 'current',
        });
    }

    exportToCsv() {
        let csvContent = "data:text/csv;charset=utf-8,";
        csvContent += "Indicador,Valor\n";
        csvContent += `Total Tickets,${this.state.kpis.total}\n`;
        csvContent += `Abiertos,${this.state.kpis.open}\n`;
        csvContent += `Cerrados,${this.state.kpis.closed}\n`;
        csvContent += `SLA Incumplido,${this.state.kpis.sla_breached}\n`;

        const encodedUri = encodeURI(csvContent);
        const link = document.createElement("a");
        link.setAttribute("href", encodedUri);
        link.setAttribute("download", "reporte_soporte.csv");
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    }
}

SupportDashboard.template = "reportes_soporte.DashboardTemplate";
registry.category("actions").add("support_ticket_dashboard_client", SupportDashboard);