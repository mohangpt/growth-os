/** @odoo-module **/

import { Component, onWillStart, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";

export class QcGrowthDashboard extends Component {
    static template = "qc_growth_os.Dashboard";

    setup() {
        this.state = useState({
            metrics: [],
            alerts: [],
            loading: true,
            error: null,
        });

        onWillStart(async () => {
            await this.fetchDashboardData();
        });
    }

    async fetchDashboardData() {
        this.state.loading = true;
        this.state.error = null;
        try {
            const [metricsRes, alertsRes] = await Promise.all([
                fetch("http://localhost:8000/api/v1/metrics/daypart"),
                fetch("http://localhost:8000/api/v1/alerts/bleeding"),
            ]);

            if (!metricsRes.ok || !alertsRes.ok) {
                throw new Error("Failed to reach Analytics API");
            }

            const metrics = await metricsRes.json();
            const alerts = await alertsRes.json();

            this.state.metrics = metrics;
            this.state.alerts = alerts;
        } catch (err) {
            console.error("QC Growth Dashboard error:", err);
            this.state.error = "Could not connect to Analytics Engine at http://localhost:8000";
        } finally {
            this.state.loading = false;
        }
    }

    async pauseCampaign(sku) {
        try {
            const res = await fetch(`http://localhost:8000/api/v1/campaigns/${sku}/pause`, {
                method: "POST",
            });
            if (res.ok) {
                await this.fetchDashboardData();
            }
        } catch (err) {
            console.error("Failed to pause campaign:", err);
        }
    }
}

registry.category("actions").add("qc_growth_os.dashboard_action", QcGrowthDashboard);
