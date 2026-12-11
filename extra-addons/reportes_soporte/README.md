# 📊 Módulo de Reportes de Soporte (Helpdesk) para Odoo 17

![Odoo Version](https://img.shields.io/badge/Odoo-17.0-purple)
![License](https://img.shields.io/badge/License-LGPL--3-blue)
![Status](https://img.shields.io/badge/Status-Stable-success)

Módulo integral de gestión de tickets y mesa de ayuda para **Odoo 17 Community**. Diseñado para centralizar las incidencias de TI de la empresa, automatizar la asignación de cargas de trabajo y proporcionar métricas avanzadas a los gerentes a través de un Dashboard interactivo construido con **OWL (JavaScript) y Chart.js**.

## ✨ Características Principales

*   **Ciclo de Vida del Ticket:** Flujo completo (Sin Asignar, Nuevo, En Proceso, Validación, Reabierto, Cerrado).
*   **Asignación Automática:** Al crear un ticket, el sistema asigna automáticamente al técnico con menos carga de trabajo activa.
*   **Control de SLA (Service Level Agreement):** 
    *   Cálculo en tiempo real del tiempo de resolución.
    *   Semáforo visual en las listas (Rojo para SLA incumplido, Verde para cerrado, Amarillo para validación).
*   **Alertas Automáticas (Cron Jobs):**
    *   Recordatorio a las 24h en estado de validación.
    *   Cierre automático del ticket a las 48h sin respuesta.
    *   **Alerta a Técnicos (1.5 Horas):** Si un técnico tarda más de 90 minutos en diagnosticar, el sistema le envía una notificación y registra el retraso.
*   **Dashboard Comparativo (OWL):**
    *   Gráficas interactivas (Líneas y Dona) con Chart.js.
    *   KPIs dinámicos con porcentajes de crecimiento/decrecimiento respecto al período anterior.
    *   Filtros interactivos por fecha, sucursal, categoría, sistema y estado.
    *   **Click-to-Filter:** Al hacer clic en un segmento de la gráfica, redirige a la lista de tickets filtrada.
    *   Exportación de KPIs a CSV.
*   **Reporte de Retrasos:** Panel exclusivo para gerentes con el histórico de tiempo de lectura excedido por técnico.
*   **Seguridad Robusta:** Reglas de registro (Record Rules) para que los usuarios solo vean sus tickets, los técnicos los suyos asignados y los gerentes vean todo.

## 👥 Roles y Permisos

El módulo define tres niveles de acceso:
1.  **Usuario de Soporte (Solicitante):** Puede crear tickets, ver sus propios casos y aceptar/rechazar soluciones.
2.  **Técnico de Soporte:** Ve los tickets asignados a él, gestiona diagnósticos y propone soluciones.
3.  **Responsable de Soporte (Manager):** Acceso total. Gestiona asignaciones, reasigna tickets, audita retrasos y accede al Dashboard de métricas.

## 🚀 Instalación

1.  Clona este repositorio dentro de tu carpeta de addons (ej. `/mnt/extra-addons/` o `/var/lib/odoo/addons/17.0/`).
    ```bash
    git clone https://github.com/tu-usuario/reportes_soporte.git