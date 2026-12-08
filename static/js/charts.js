/**
 * Shared Chart.js helpers for the CVD Risk Prediction System.
 */

/**
 * Build a horizontal bar chart for feature importance.
 *
 * @param {string}   canvasId   - ID of the <canvas> element
 * @param {string[]} labels     - Feature names
 * @param {number[]} values     - Importance scores
 */
function renderFeatureChart(canvasId, labels, values) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [{
                label: 'Importance Score',
                data: values,
                backgroundColor: 'rgba(220, 53, 69, 0.8)',
                borderColor:     '#dc3545',
                borderWidth: 1,
                borderRadius: 5
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: (ctx) => ` Score: ${ctx.parsed.x.toFixed(4)}`
                    }
                }
            },
            scales: {
                x: {
                    beginAtZero: true,
                    title: { display: true, text: 'Importance Score' }
                },
                y: {
                    title: { display: true, text: 'Feature' }
                }
            }
        }
    });
}

/**
 * Build a doughnut risk gauge.
 *
 * @param {string} canvasId  - ID of the <canvas> element
 * @param {number} riskValue - 0 (low) or 1 (high)
 */
function renderRiskGauge(canvasId, riskValue) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    const riskPct = riskValue === 1 ? 75 : 25;
    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Risk', 'Safe'],
            datasets: [{
                data: [riskPct, 100 - riskPct],
                backgroundColor: [riskValue === 1 ? '#dc3545' : '#fd7e14', '#198754'],
                borderWidth: 2
            }]
        },
        options: {
            cutout: '70%',
            plugins: {
                legend: { display: true, position: 'bottom' }
            }
        }
    });
}
