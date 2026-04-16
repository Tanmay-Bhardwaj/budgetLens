document.addEventListener('DOMContentLoaded', () => {
    // 1. Theme Toggle
    const themeBtn = document.getElementById('theme-toggle');
    if (themeBtn) {
        themeBtn.addEventListener('click', () => {
            const root = document.documentElement;
            const current = root.getAttribute('data-theme');
            const newTheme = current === 'light' ? 'dark' : 'light';
            root.setAttribute('data-theme', newTheme);
            localStorage.setItem('theme', newTheme);
            updateChartsTheme();
        });
    }

    // 2. Budget Analysis Logic
    const uploadZone = document.getElementById('pdf-input');
    const demoBtn = document.getElementById('demo-btn');

    if (uploadZone) {
        const dropZone = document.getElementById('upload-zone-label');
        
        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
            dropZone.addEventListener(eventName, preventDefaults, false);
        });

        function preventDefaults(e) { e.preventDefault(); e.stopPropagation(); }

        ['dragenter', 'dragover'].forEach(eventName => {
            dropZone.addEventListener(eventName, () => dropZone.classList.add('dragover'), false);
        });

        ['dragleave', 'drop'].forEach(eventName => {
            dropZone.addEventListener(eventName, () => dropZone.classList.remove('dragover'), false);
        });

        dropZone.addEventListener('drop', (e) => {
            const dt = e.dataTransfer;
            const files = dt.files;
            if (files.length > 0) handleFile(files[0]);
        });

        uploadZone.addEventListener('change', (e) => {
            if (e.target.files.length > 0) handleFile(e.target.files[0]);
        });
    }

    if (demoBtn) {
        demoBtn.addEventListener('click', () => {
            startAnalysis(null, true);
        });
    }

    let currentResults = [];

    function handleFile(file) {
        if (!file || file.type !== "application/pdf") {
            alert("Please upload a valid PDF file.");
            return;
        }
        startAnalysis(file, false);
    }

    async function startAnalysis(file, isDemo) {
        document.getElementById('empty-state').hidden = true;
        document.getElementById('processing-state').hidden = false;
        document.getElementById('results-state').hidden = true;

        const formData = new FormData();
        if (isDemo) {
            formData.append('demo', 'true');
        } else {
            formData.append('demo', 'false');
            formData.append('pdf', file);
        }

        try {
            const response = await fetch('/api/analyze', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) throw new Error("Analysis failed.");
            
            const data = await response.json();
            currentResults = data.results;
            
            document.getElementById('loaded-filename').textContent = isDemo ? "Demo Budget Data" : file.name;
            document.getElementById('loaded-count').textContent = `${data.total} lines analysed`;
            
            animateValue("kpi-bullish", 0, data.bullish, 1000);
            animateValue("kpi-bearish", 0, data.bearish, 1000);
            animateValue("kpi-neutral", 0, data.neutral, 1000);

            renderTable(data.results);
            renderWatchlist(data.results);
            renderCharts(data);

            document.getElementById('processing-state').hidden = true;
            document.getElementById('results-state').hidden = false;

        } catch (error) {
            console.error(error);
            alert("An error occurred during analysis.");
            document.getElementById('processing-state').hidden = true;
            document.getElementById('empty-state').hidden = false;
        }
    }

    function animateValue(id, start, end, duration) {
        const obj = document.getElementById(id);
        if(!obj) return;
        let startTimestamp = null;
        const step = (timestamp) => {
            if (!startTimestamp) startTimestamp = timestamp;
            const progress = Math.min((timestamp - startTimestamp) / duration, 1);
            obj.innerHTML = Math.floor(progress * (end - start) + start);
            if (progress < 1) {
                window.requestAnimationFrame(step);
            }
        };
        window.requestAnimationFrame(step);
    }

    function renderTable(results) {
        const tbody = document.getElementById('results-tbody');
        if(!tbody) return;
        tbody.innerHTML = '';
        results.forEach(r => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${r.sector}</td>
                <td><span class="badge badge-${r.label.toLowerCase()}">${r.label}</span></td>
                <td>${(r.confidence * 100).toFixed(0)}%</td>
                <td><strong>${r.stocks}</strong></td>
                <td style="font-size: 0.85rem;">"${r.line}"</td>
            `;
            tbody.appendChild(tr);
        });
    }

    function renderWatchlist(results) {
        const grid = document.getElementById('watchlist-grid');
        if(!grid) return;
        grid.innerHTML = '';
        
        const bullishResults = results.filter(r => r.label === 'Bullish');
        const uniqueSectors = {};
        bullishResults.forEach(r => {
            if(!uniqueSectors[r.sector]) {
                uniqueSectors[r.sector] = r.stocks;
            }
        });

        for (const [sector, stocks] of Object.entries(uniqueSectors)) {
            grid.innerHTML += `
                <div class="watch-item">
                    <div class="watch-item-sector">${sector}</div>
                    <div class="watch-item-stocks">${stocks}</div>
                </div>
            `;
        }
        
        if(Object.keys(uniqueSectors).length === 0) {
            grid.innerHTML = `<p style="grid-column: 1/-1; color: var(--text-muted);">No bullish signals found.</p>`;
        }
    }

    // Filters
    const filterBtns = document.querySelectorAll('.filter-btn');
    filterBtns.forEach(btn => {
        btn.addEventListener('click', (e) => {
            filterBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            const filter = btn.getAttribute('data-filter');
            
            if (filter === 'all') {
                renderTable(currentResults);
            } else {
                renderTable(currentResults.filter(r => r.label === filter));
            }
        });
    });

    // Clear
    const clearBtn = document.getElementById('clear-btn');
    if (clearBtn) {
        clearBtn.addEventListener('click', () => {
            document.getElementById('results-state').hidden = true;
            document.getElementById('empty-state').hidden = false;
            if(donutChartInstance) donutChartInstance.destroy();
            if(barChartInstance) barChartInstance.destroy();
            currentResults = [];
        });
    }

    // CSV Download
    const csvBtn = document.getElementById('csv-btn');
    if (csvBtn) {
        csvBtn.addEventListener('click', () => {
            if (currentResults.length === 0) return;
            const headers = ["Sector", "Sentiment", "Confidence", "Stocks to Watch", "Budget Line"];
            const rows = currentResults.map(r => 
                [r.sector, r.label, r.confidence, `"${r.stocks}"`, `"${r.line.replace(/"/g, '""')}"`].join(',')
            );
            const csv = [headers.join(','), ...rows].join('\n');
            const blob = new Blob([csv], { type: 'text/csv' });
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.setAttribute('href', url);
            a.setAttribute('download', 'budget_analysis.csv');
            a.click();
        });
    }

    // JSON Download
    const jsonBtn = document.getElementById('json-btn');
    if (jsonBtn) {
        jsonBtn.addEventListener('click', () => {
            if (currentResults.length === 0) return;
            const blob = new Blob([JSON.stringify(currentResults, null, 2)], { type: 'application/json' });
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.setAttribute('href', url);
            a.setAttribute('download', 'budget_analysis.json');
            a.click();
        });
    }

    // Charts
    let donutChartInstance = null;
    let barChartInstance = null;

    function renderCharts(data) {
        const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
        const textColor = isDark ? '#e8e4d8' : '#1a1710';
        
        const colors = {
            bullish: isDark ? '#4aaa70' : '#1a6b3c',
            bearish: isDark ? '#cc5555' : '#8b1a1a',
            neutral: isDark ? '#d4a520' : '#b8860b'
        };

        const ctxDonut = document.getElementById('donut-chart');
        if (ctxDonut) {
            if (donutChartInstance) donutChartInstance.destroy();
            donutChartInstance = new Chart(ctxDonut, {
                type: 'doughnut',
                data: {
                    labels: ['Bullish', 'Bearish', 'Neutral'],
                    datasets: [{
                        data: [data.bullish, data.bearish, data.neutral],
                        backgroundColor: [colors.bullish, colors.bearish, colors.neutral],
                        borderWidth: 0
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { position: 'bottom', labels: { color: textColor, font: { family: 'DM Sans' } } }
                    }
                }
            });
        }

        const sectorCounts = {};
        data.results.forEach(r => {
            sectorCounts[r.sector] = (sectorCounts[r.sector] || 0) + 1;
        });
        const chartLabels = Object.keys(sectorCounts);
        const chartData = Object.values(sectorCounts);

        const ctxBar = document.getElementById('bar-chart');
        if (ctxBar) {
            if(barChartInstance) barChartInstance.destroy();
            barChartInstance = new Chart(ctxBar, {
                type: 'bar',
                data: {
                    labels: chartLabels,
                    datasets: [{
                        label: 'Mentions',
                        data: chartData,
                        backgroundColor: isDark ? '#4a80b8' : '#1a3a5c',
                        borderRadius: 4
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: {
                        y: { ticks: { color: textColor, font: { family: 'DM Sans' } }, grid: { color: isDark ? '#2a3045' : '#d4cfc0' } },
                        x: { ticks: { color: textColor, font: { family: 'DM Sans' } }, grid: { display: false } }
                    }
                }
            });
        }
    }

    function updateChartsTheme() {
        if(donutChartInstance || barChartInstance) {
            const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
            const textColor = isDark ? '#e8e4d8' : '#1a1710';
            
            if(donutChartInstance && donutChartInstance.options.plugins.legend.labels.color) {
                donutChartInstance.options.plugins.legend.labels.color = textColor;
                donutChartInstance.update();
            }
            if(barChartInstance) {
                barChartInstance.options.scales.x.ticks.color = textColor;
                barChartInstance.options.scales.y.ticks.color = textColor;
                barChartInstance.options.scales.y.grid.color = isDark ? '#2a3045' : '#d4cfc0';
                barChartInstance.data.datasets[0].backgroundColor = isDark ? '#4a80b8' : '#1a3a5c';
                barChartInstance.update();
            }
        }
    }

});
