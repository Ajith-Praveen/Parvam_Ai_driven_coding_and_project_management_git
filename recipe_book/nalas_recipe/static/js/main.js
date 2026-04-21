// Theme Management
function setTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    saveThemePreferences(theme, document.documentElement.getAttribute('data-accent'));
}

function setAccent(accent) {
    document.documentElement.setAttribute('data-accent', accent);
    saveThemePreferences(document.documentElement.getAttribute('data-theme'), accent);
}

function saveThemePreferences(theme, accent) {
    fetch('/recipes/theme', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ theme: theme, accent: accent })
    });
}

// Mobile Sidebar Management
function toggleSidebar() {
    const sidebar = document.querySelector('.sidebar');
    if (sidebar) sidebar.classList.toggle('mobile-open');
}

document.querySelector('.main-content')?.addEventListener('click', () => {
    const sidebar = document.querySelector('.sidebar');
    if (sidebar && sidebar.classList.contains('mobile-open')) {
        sidebar.classList.remove('mobile-open');
    }
});

// Side Panel Management
function openRecipePanel(recipeId) {
    const overlay = document.getElementById('sidePanelOverlay');
    const panel = document.getElementById('recipeSidePanel');
    
    // Fetch recipe details
    fetch(`/recipes/recipe/${recipeId}`)
        .then(response => response.text())
        .then(html => {
            panel.innerHTML = html;
            
            // Extract embedded script and run it
            const scripts = panel.getElementsByTagName('script');
            for(let i = 0; i < scripts.length; i++) {
                eval(scripts[i].innerText);
            }
            
            overlay.classList.add('active');
            panel.classList.add('active');
        })
        .catch(error => console.error('Error fetching recipe:', error));
}

function closeRecipePanel() {
    document.getElementById('sidePanelOverlay').classList.remove('active');
    document.getElementById('recipeSidePanel').classList.remove('active');
}

// Close panel when clicking outside
document.getElementById('sidePanelOverlay')?.addEventListener('click', closeRecipePanel);

// Dynamic Ingredient Calculator
function updateRecipeView() {
    if (!window.currentRecipeData) return;
    
    const variantIndex = document.getElementById('variantSelector')?.value || 0;
    const servings = parseInt(document.getElementById('servingsInput')?.value || 1);
    
    const variant = window.currentRecipeData.variants[variantIndex];
    
    // Update Ingredients and Steps
    const ingredientsSection = document.querySelector('.ingredients-section');
    const stepsSection = document.querySelector('.steps-section');
    
    if (variant && ingredientsSection && stepsSection) {
        let activeSections = [];
        
        if (variant.is_modifier) {
            // Base off Standard variant
            const standardVariant = window.currentRecipeData.variants.find(v => !v.is_modifier) || window.currentRecipeData.variants[0];
            activeSections = JSON.parse(JSON.stringify(standardVariant.sections || []));
            
            // Merge extra ingredients
            if (variant.extra_ingredients && variant.extra_ingredients.length > 0) {
                variant.extra_ingredients.forEach(extraIng => {
                    let replaced = false;
                    for (let sec of activeSections) {
                        if (sec.ingredients) {
                            const matchIdx = sec.ingredients.findIndex(i => i.name.toLowerCase().trim() === extraIng.name.toLowerCase().trim());
                            if (matchIdx !== -1) {
                                sec.ingredients[matchIdx] = extraIng;
                                replaced = true;
                                break;
                            }
                        }
                    }
                    if (!replaced && activeSections.length > 0) {
                        if (!activeSections[0].ingredients) activeSections[0].ingredients = [];
                        activeSections[0].ingredients.push(extraIng);
                    }
                });
            }
            
            // Merge extra steps
            if (variant.extra_steps && variant.extra_steps.length > 0) {
                if (activeSections.length > 0) {
                    if (!activeSections[activeSections.length - 1].steps) activeSections[activeSections.length - 1].steps = [];
                    activeSections[activeSections.length - 1].steps.push(...variant.extra_steps);
                }
            }
        } else {
            activeSections = variant.sections || [];
        }
        
        let ingHtml = '<h3>Ingredients</h3>';
        let stepHtml = '<h3>Cooking Instructions</h3>';
        
        activeSections.forEach(sec => {
            if(activeSections.length > 1 && sec.name) {
                ingHtml += `<h4 style="margin-top: 20px; color: var(--text-main); font-family: var(--font-primary); font-size: 1.1rem; border-bottom: 1px solid var(--border-color); padding-bottom: 5px; margin-bottom: 10px;">${sec.name}</h4>`;
                stepHtml += `<h4 style="margin-top: 20px; color: var(--text-main); font-family: var(--font-primary); font-size: 1.1rem; border-bottom: 1px solid var(--border-color); padding-bottom: 5px; margin-bottom: 10px;">${sec.name}</h4>`;
            }
            
            ingHtml += `<ul class="ingredients-list">`;
            if (sec.ingredients) {
                sec.ingredients.forEach(ing => {
                    const qtyMatch = ing.qty.match(/([\d.]+)\s*([a-zA-Z]*)/);
                    let displayQty = ing.qty;
                    if (qtyMatch && qtyMatch[1]) {
                        const amount = parseFloat(qtyMatch[1]) * servings;
                        const unit = qtyMatch[2] ? ` ${qtyMatch[2]}` : '';
                        displayQty = `${amount}${unit}`;
                    }
                    ingHtml += `<li><span>${ing.name}</span> <span>${displayQty}</span></li>`;
                });
            }
            ingHtml += `</ul>`;
            
            stepHtml += `<ul class="steps-list">`;
            if (sec.steps) {
                const unitRegex = /(\d+(?:\.\d+)?)\s*(ml|l|g|kg|cup|cups|tbsp|tsp|oz|lb|lbs|liter|liters|gram|grams|piece|pieces)\b/gi;
                sec.steps.forEach(step => {
                    let scaledStep = step.replace(unitRegex, (match, amount, unit) => {
                        let newAmount = parseFloat(amount) * servings;
                        // Format nicely
                        newAmount = Number.isInteger(newAmount) ? newAmount : newAmount.toFixed(2).replace(/\.?0+$/, '');
                        return `${newAmount} ${unit}`;
                    });
                    stepHtml += `<li>${scaledStep}</li>`;
                });
            }
            stepHtml += `</ul>`;
        });
        
        ingredientsSection.innerHTML = ingHtml;
        stepsSection.innerHTML = stepHtml;
        
        // Update Export PDF link
        const exportBtn = document.querySelector('.action-btn[title="Export PDF"]');
        if (exportBtn) {
            const baseUrl = exportBtn.getAttribute('data-base-url') || exportBtn.href.split('?')[0];
            if (!exportBtn.hasAttribute('data-base-url')) {
                exportBtn.setAttribute('data-base-url', baseUrl);
            }
            exportBtn.href = `${baseUrl}?servings=${servings}&variant=${variantIndex}`;
        }
    }
}

function changeServings(delta) {
    const input = document.getElementById('servingsInput');
    if (input) {
        let val = parseInt(input.value) + delta;
        if (val >= parseInt(input.min) && val <= parseInt(input.max)) {
            input.value = val;
            updateRecipeView();
        }
    }
}

// Favorites Management
function toggleFavorite(event, recipeId) {
    event.stopPropagation(); // Prevent opening card if clicked from grid
    const btn = event.currentTarget;
    
    fetch(`/recipes/favorite/${recipeId}`, {
        method: 'POST'
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            // Sync dashboard badge
            const dashboardBadge = document.querySelector(`.recipe-card[onclick*="${recipeId}"] .favorite-badge`);
            if (dashboardBadge) {
                if (data.is_favorite) dashboardBadge.classList.add('active');
                else dashboardBadge.classList.remove('active');
            }
            
            // Sync panel action button
            const panelBadge = document.querySelector(`.side-panel .action-btn[onclick*="${recipeId}"]`);
            if (panelBadge && panelBadge.title === 'Favorite') {
                if (data.is_favorite) panelBadge.classList.add('active');
                else panelBadge.classList.remove('active');
            }
        }
    });
}

// Flash Message Auto-Hide
setTimeout(() => {
    const flashes = document.querySelectorAll('.flash');
    flashes.forEach(flash => {
        flash.style.opacity = '0';
        setTimeout(() => flash.remove(), 500);
    });
}, 5000);

// Custom Confirm Modal
function showCustomConfirm(title, message, formId) {
    const overlay = document.getElementById('customConfirmOverlay');
    if (!overlay) return;
    
    document.getElementById('confirmTitle').textContent = title;
    document.getElementById('confirmMessage').textContent = message;
    
    overlay.classList.add('active');
    
    const acceptBtn = document.getElementById('confirmAcceptBtn');
    // Clone to remove previous event listeners
    const newAcceptBtn = acceptBtn.cloneNode(true);
    acceptBtn.parentNode.replaceChild(newAcceptBtn, acceptBtn);
    
    newAcceptBtn.onclick = function() {
        const form = document.getElementById(formId);
        if(form) form.submit();
    };
}

function closeCustomConfirm() {
    const overlay = document.getElementById('customConfirmOverlay');
    if (overlay) overlay.classList.remove('active');
}
