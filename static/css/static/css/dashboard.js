// =====================================================================
// FinAI Dashboard Charts & Interactive Utilities
// =====================================================================

document.addEventListener('DOMContentLoaded', function () {
    // 1. Live AI Expense Category Auto-Detector
    const expenseTitleInput = document.getElementById('expenseTitleInput');
    const expenseCategorySelect = document.getElementById('expenseCategorySelect');
    const aiPredictionBadge = document.getElementById('aiPredictionBadge');

    let debounceTimer;
    if (expenseTitleInput && expenseCategorySelect) {
        expenseTitleInput.addEventListener('input', function () {
            clearTimeout(debounceTimer);
            const val = this.value.trim();
            if (val.length < 3) {
                if (aiPredictionBadge) aiPredictionBadge.classList.add('d-none');
                return;
            }

            debounceTimer = setTimeout(async () => {
                try {
                    const resp = await fetch('/api/auto-categorize', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ title: val })
                    });
                    const data = await resp.json();
                    if (data.success && data.category_id) {
                        expenseCategorySelect.value = data.category_id;
                        if (aiPredictionBadge) {
                            aiPredictionBadge.textContent = `⚡ AI Detected: ${data.category_name}`;
                            aiPredictionBadge.classList.remove('d-none');
                        }
                    }
                } catch (e) {
                    console.log('Category auto-detection skipped');
                }
            }, 300);
        });
    }

    // 2. Budget Optimizer Button
    const runOptimizerBtn = document.getElementById('runOptimizerBtn');
    const optimizerResultsDiv = document.getElementById('optimizerResults');
    const applyOptimizerBtn = document.getElementById('applyOptimizerBtn');

    if (runOptimizerBtn) {
        runOptimizerBtn.addEventListener('click', async function () {
            const targetSavings = document.getElementById('optTargetSavings')?.value || 0;
            const monthStr = document.getElementById('optMonth')?.value || '';

            runOptimizerBtn.disabled = true;
            runOptimizerBtn.innerHTML = '<span class="spinner-border spinner-border-sm"></span> Solving Model (Eq 5.1)...';

            try {
                const resp = await fetch('/api/optimize-budgets', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ target_savings: targetSavings, month: monthStr })
                });
                const res = await resp.json();
                runOptimizerBtn.disabled = false;
                runOptimizerBtn.innerHTML = '<i class="bi bi-cpu"></i> Re-calculate';

                if (res.success && optimizerResultsDiv) {
                    optimizerResultsDiv.classList.remove('d-none');
                    document.getElementById('optMsg').textContent = res.message;
                    document.getElementById('optCurrentSavings').textContent = '₹' + res.current_savings.toLocaleString();
                    document.getElementById('optProjectedSavings').textContent = '₹' + res.new_projected_savings.toLocaleString();
                    document.getElementById('optTotalCuts').textContent = '₹' + res.total_cuts_recommended.toLocaleString();

                    // Render recommended table rows
                    const tbody = document.getElementById('optTableBody');
                    tbody.innerHTML = '';
                    res.category_recommendations.forEach(c => {
                        const tr = document.createElement('tr');
                        const cutBadge = c.cut_amount > 0 
                            ? `<span class="badge bg-danger">-₹${c.cut_amount.toLocaleString()}</span>` 
                            : `<span class="badge bg-light text-muted">No change</span>`;
                        tr.innerHTML = `
                            <td><strong>${c.category_name}</strong> <span class="badge bg-light text-dark">w=${c.w_j}</span></td>
                            <td>₹${c.current_budget.toLocaleString()}</td>
                            <td class="text-danger">${cutBadge}</td>
                            <td class="text-success fw-bold">₹${c.proposed_budget.toLocaleString()}</td>
                        `;
                        tbody.appendChild(tr);
                    });

                    // Store recommendation in apply button
                    if (applyOptimizerBtn) {
                        applyOptimizerBtn.classList.remove('d-none');
                        applyOptimizerBtn.onclick = async function () {
                            applyOptimizerBtn.disabled = true;
                            applyOptimizerBtn.innerHTML = '<span class="spinner-border spinner-border-sm"></span> Applying...';
                            const appResp = await fetch('/budgets/apply-recommendations', {
                                method: 'POST',
                                headers: { 'Content-Type': 'application/json' },
                                body: JSON.stringify({ recommendations: res.category_recommendations, month: monthStr })
                            });
                            const appData = await appResp.json();
                            alert(appData.message);
                            window.location.reload();
                        };
                    }
                } else {
                    alert(res.message || "Optimization could not be completed.");
                }
            } catch (err) {
                runOptimizerBtn.disabled = false;
                runOptimizerBtn.innerHTML = '<i class="bi bi-cpu"></i> Run AI Optimization';
                alert("Error connecting to optimization service.");
            }
        });
    }
});
