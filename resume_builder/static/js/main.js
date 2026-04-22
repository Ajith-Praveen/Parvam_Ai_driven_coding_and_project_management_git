document.addEventListener('DOMContentLoaded', () => {
    initTheme();
    initNav();
    initBuilder();
    initUpgrader();
    initChecker();
});

// ==================== THEME ====================
function initTheme() {
    const themeToggle = document.getElementById('themeToggle');
    const sunIcon = document.getElementById('sunIcon');
    const moonIcon = document.getElementById('moonIcon');
    
    const savedTheme = localStorage.getItem('theme');
    const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    
    if (savedTheme === 'light' || (!savedTheme && !prefersDark)) {
        document.documentElement.setAttribute('data-theme', 'light');
        if(sunIcon) sunIcon.style.display = 'none';
        if(moonIcon) moonIcon.style.display = 'block';
    } else {
        document.documentElement.removeAttribute('data-theme');
        if(sunIcon) sunIcon.style.display = 'block';
        if(moonIcon) moonIcon.style.display = 'none';
    }

    if (themeToggle) {
        themeToggle.addEventListener('click', () => {
            const currentTheme = document.documentElement.getAttribute('data-theme');
            if (currentTheme === 'light') {
                document.documentElement.removeAttribute('data-theme');
                localStorage.setItem('theme', 'dark');
                sunIcon.style.display = 'block';
                moonIcon.style.display = 'none';
            } else {
                document.documentElement.setAttribute('data-theme', 'light');
                localStorage.setItem('theme', 'light');
                sunIcon.style.display = 'none';
                moonIcon.style.display = 'block';
            }
        });
    }
}

// ==================== NAV ====================
function initNav() {
    const path = window.location.pathname;
    document.querySelectorAll('.nav-links a').forEach(a => a.classList.remove('active'));
    if (path === '/') document.getElementById('nav-builder')?.classList.add('active');
    else if (path === '/upgrade') document.getElementById('nav-upgrade')?.classList.add('active');
    else if (path === '/checker') document.getElementById('nav-checker')?.classList.add('active');
}

// ==================== BUILDER ====================
let projectsData = [];
let experienceData = [];
let educationData = [];

const techKeywords = ["javascript","python","java","c++","c#","ruby","php","html","css","sql","react","angular","vue","node","express","django","flask","aws","docker","kubernetes","git","ci/cd","machine learning","data analysis","agile","mongodb","postgresql","mysql","typescript","graphql","redis","linux"];

function autoExtractSkills() {
    const skillsInput = document.getElementById('editSkills');
    if (!skillsInput) return;
    let currentSkills = skillsInput.value.split(',').map(s => s.trim()).filter(s => s);
    const lowercaseSkills = currentSkills.map(s => s.toLowerCase());
    let allText = projectsData.map(p => p.description).join(' ').toLowerCase();
    allText += ' ' + experienceData.map(e => e.description).join(' ').toLowerCase();
    techKeywords.forEach(kw => {
        if (allText.includes(kw) && !lowercaseSkills.includes(kw)) {
            currentSkills.push(kw.charAt(0).toUpperCase() + kw.slice(1));
            lowercaseSkills.push(kw);
        }
    });
    skillsInput.value = currentSkills.join(', ');
}

window.addProject = function() { projectsData.push({ title: '', link: '', date: '', description: '' }); renderProjectsEditor(); updatePreview(); };
window.removeProject = function(i) { projectsData.splice(i, 1); renderProjectsEditor(); updatePreview(); };
window.updateProject = function(i, field, val) { projectsData[i][field] = val; if (field === 'description') autoExtractSkills(); updatePreview(); };
function renderProjectsEditor() {
    const c = document.getElementById('projectsContainer'); if(!c) return;
    c.innerHTML = projectsData.map((p, i) => `
        <div class="item-card">
            <button class="remove-btn" onclick="removeProject(${i})">×</button>
            <input type="text" class="input-field" style="margin-bottom:8px" placeholder="Project Name" value="${esc(p.title)}" oninput="updateProject(${i}, 'title', this.value)">
            <input type="text" class="input-field" style="margin-bottom:8px" placeholder="Link (github/url)" value="${esc(p.link)}" oninput="updateProject(${i}, 'link', this.value)">
            <input type="text" class="input-field" style="margin-bottom:8px" placeholder="Date" value="${esc(p.date)}" oninput="updateProject(${i}, 'date', this.value)">
            <textarea class="input-field" style="min-height:60px" placeholder="Bullet points (use •)" oninput="updateProject(${i}, 'description', this.value)">${esc(p.description)}</textarea>
        </div>
    `).join('');
}

window.addExperience = function() { experienceData.push({ company: '', role: '', date: '', description: '' }); renderExperienceEditor(); updatePreview(); };
window.removeExperience = function(i) { experienceData.splice(i, 1); renderExperienceEditor(); updatePreview(); };
window.updateExperience = function(i, field, val) { experienceData[i][field] = val; if (field === 'description') autoExtractSkills(); updatePreview(); };
function renderExperienceEditor() {
    const c = document.getElementById('experienceContainer'); if(!c) return;
    c.innerHTML = experienceData.map((p, i) => `
        <div class="item-card">
            <button class="remove-btn" onclick="removeExperience(${i})">×</button>
            <input type="text" class="input-field" style="margin-bottom:8px" placeholder="Company" value="${esc(p.company)}" oninput="updateExperience(${i}, 'company', this.value)">
            <input type="text" class="input-field" style="margin-bottom:8px" placeholder="Role" value="${esc(p.role)}" oninput="updateExperience(${i}, 'role', this.value)">
            <input type="text" class="input-field" style="margin-bottom:8px" placeholder="Date" value="${esc(p.date)}" oninput="updateExperience(${i}, 'date', this.value)">
            <textarea class="input-field" style="min-height:60px" placeholder="Description/Bullets..." oninput="updateExperience(${i}, 'description', this.value)">${esc(p.description)}</textarea>
        </div>
    `).join('');
}

window.addEducation = function() { educationData.push({ school: '', degree: '', date: '' }); renderEducationEditor(); updatePreview(); };
window.removeEducation = function(i) { educationData.splice(i, 1); renderEducationEditor(); updatePreview(); };
window.updateEducation = function(i, field, val) { educationData[i][field] = val; updatePreview(); };
function renderEducationEditor() {
    const c = document.getElementById('educationContainer'); if(!c) return;
    c.innerHTML = educationData.map((p, i) => `
        <div class="item-card">
            <button class="remove-btn" onclick="removeEducation(${i})">×</button>
            <input type="text" class="input-field" style="margin-bottom:8px" placeholder="School/University" value="${esc(p.school)}" oninput="updateEducation(${i}, 'school', this.value)">
            <input type="text" class="input-field" style="margin-bottom:8px" placeholder="Degree" value="${esc(p.degree)}" oninput="updateEducation(${i}, 'degree', this.value)">
            <input type="text" class="input-field" style="margin-bottom:8px" placeholder="Date" value="${esc(p.date)}" oninput="updateEducation(${i}, 'date', this.value)">
        </div>
    `).join('');
}

function esc(str) { return (str || '').replace(/"/g, '&quot;'); }

function formatBullets(text) {
    if (!text) return '';
    const lines = text.split('\n').map(l => l.trim()).filter(l => l);
    // If lines start with bullet chars, format as list
    const hasBullets = lines.some(l => l.startsWith('•') || l.startsWith('-') || l.startsWith('*'));
    if (hasBullets) {
        const items = lines.map(l => {
            const cleaned = l.replace(/^[•\-\*]\s*/, '');
            return `<li>${cleaned}</li>`;
        }).join('');
        return `<ul class="res-bullet-list">${items}</ul>`;
    }
    // Otherwise just render as paragraph text
    return `<div class="res-text">${text.replace(/\n/g, '<br>')}</div>`;
}

function formatUpgradeText(text) {
    if (!text) return '';
    const lines = text.split('\n').map(l => l.trim()).filter(l => l);
    const hasBullets = lines.some(l => l.startsWith('•') || l.startsWith('-') || l.startsWith('*'));
    if (hasBullets) {
        const items = lines.map(l => {
            const cleaned = l.replace(/^[•\-\*]\s*/, '');
            return `<li>${cleaned}</li>`;
        }).join('');
        return `<ul class="res-bullet-list">${items}</ul>`;
    }
    return `<div class="res-text">${text.replace(/\n/g, '<br>')}</div>`;
}

function initBuilder() {
    if (window.location.pathname !== '/') return;

    window.updatePreview = function() {
        if(!document.getElementById('previewName')) return;
        const name = document.getElementById('editName')?.value || 'Your Name';
        const title = document.getElementById('editTitle')?.value || '';
        const email = document.getElementById('editEmail')?.value || '';
        const phone = document.getElementById('editPhone')?.value || '';
        const summary = document.getElementById('editSummary')?.value || '';
        const skills = document.getElementById('editSkills')?.value || '';

        document.getElementById('previewName').innerText = name.toUpperCase();
        document.getElementById('previewTitle').innerText = title;
        
        let contactParts = [];
        if (phone) contactParts.push('📞 ' + phone);
        if (email) contactParts.push('✉️ ' + email);
        document.getElementById('previewContact').innerHTML = contactParts.join(' &nbsp;|&nbsp; ');
        
        document.getElementById('previewSummary').innerText = summary;
        document.getElementById('previewSkills').innerText = skills;

        document.getElementById('previewEducation').innerHTML = educationData.map(e => `
            <div class="res-item-block">
                <div class="res-item-header">
                    <span class="res-item-title">${e.school}</span>
                    <span class="res-item-date">${e.date}</span>
                </div>
                <p class="res-item-subtitle">${e.degree}</p>
            </div>
        `).join('');

        document.getElementById('previewExperience').innerHTML = experienceData.map(e => `
            <div class="res-item-block">
                <div class="res-item-header">
                    <span class="res-item-title">${e.company}</span>
                    <span class="res-item-date">${e.date}</span>
                </div>
                <p class="res-item-subtitle">${e.role}</p>
                ${formatBullets(e.description)}
            </div>
        `).join('');

        document.getElementById('previewProjects').innerHTML = projectsData.map(p => `
            <div class="res-item-block">
                <div class="res-item-header">
                    <span class="res-item-title">${p.title}</span>
                    <span class="res-item-date">${p.date}</span>
                </div>
                ${p.link ? `<a class="res-item-link">${p.link}</a>` : ''}
                ${formatBullets(p.description)}
            </div>
        `).join('');
    };

    renderProjectsEditor();
    renderExperienceEditor();
    renderEducationEditor();
    updatePreview();
}


// ==================== UPGRADER ====================
function initUpgrader() {
    if (window.location.pathname !== '/upgrade') return;

    // Drag and drop
    setupDropZone('upgradeDropZone', 'upgradeFileUpload', 'upgradeUploadContent');

    const form = document.getElementById('upgradeForm');
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const btn = document.getElementById('upgradeSubmitBtn');
        const btnText = document.getElementById('upgradeBtnText');
        const fileInput = document.getElementById('upgradeFileUpload');
        const jobRole = document.getElementById('upgradeJobRole').value;

        if (!fileInput.files.length) { alert('Please upload a PDF resume.'); return; }

        btnText.innerText = 'Analyzing & Upgrading...';
        btn.disabled = true;

        const formData = new FormData();
        formData.append('resume', fileInput.files[0]);
        formData.append('job_role', jobRole);

        try {
            const resp = await fetch('/api/upgrade-resume', { method: 'POST', body: formData });
            const data = await resp.json();
            if (data.error) { alert(data.error); return; }
            
            renderUpgradedResume(data.upgraded);
            document.getElementById('upgradeUploadSection').style.display = 'none';
            document.getElementById('upgradeResultSection').style.display = 'block';
        } catch (err) {
            console.error(err);
            alert('Upgrade failed. Is the backend running?');
        } finally {
            btnText.innerText = 'Upgrade My Resume →';
            btn.disabled = false;
        }
    });
}

function renderUpgradedResume(u) {
    const el = document.getElementById('upgradedResumePreview');
    
    let contactParts = [];
    if (u.phone) contactParts.push('📞 ' + u.phone);
    if (u.email) contactParts.push('✉️ ' + u.email);
    
    el.innerHTML = `
        <div class="res-header">
            <h1>${(u.name || 'Your Name').toUpperCase()}</h1>
            <p class="res-contact">${contactParts.join(' &nbsp;|&nbsp; ')}</p>
        </div>

        <div class="res-grid">
            <div class="res-col-left">
                <div class="res-section-title">Summary</div>
                <div class="res-text">${(u.summary || '').replace(/\n/g, '<br>')}</div>

                <div class="res-section-title">Technical Skills</div>
                <div class="res-skills-list">${u.skills || ''}</div>

                ${u.education && u.education !== 'Not provided' ? `
                    <div class="res-section-title">Education</div>
                    <div class="res-text">${u.education.replace(/\n/g, '<br>')}</div>
                ` : ''}

                ${u.certifications ? `
                    <div class="res-section-title">Certifications</div>
                    <div class="res-text">${u.certifications.replace(/\n/g, '<br>')}</div>
                ` : ''}

                ${u.languages ? `
                    <div class="res-section-title">Languages</div>
                    <div class="res-text">${u.languages.replace(/\n/g, '<br>')}</div>
                ` : ''}
            </div>

            <div class="res-col-right">
                <div class="res-section-title">Work Experience</div>
                ${formatUpgradeText(u.experience)}

                ${u.projects ? `
                    <div class="res-section-title">Projects</div>
                    ${formatUpgradeText(u.projects)}
                ` : ''}
            </div>
        </div>
    `;
}


// ==================== ATS CHECKER ====================
function initChecker() {
    if (window.location.pathname !== '/checker') return;

    setupDropZone('checkerDropZone', 'checkerFileUpload', 'checkerUploadContent');

    const form = document.getElementById('checkerForm');
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const btn = document.getElementById('checkerSubmitBtn');
        const btnText = document.getElementById('checkerBtnText');
        const fileInput = document.getElementById('checkerFileUpload');
        const careerField = document.getElementById('checkerCareerField').value;

        if (!fileInput.files.length) { alert('Please upload a PDF resume.'); return; }

        btnText.innerText = 'Scanning resume...';
        btn.disabled = true;

        const formData = new FormData();
        formData.append('resume', fileInput.files[0]);
        formData.append('career_field', careerField);

        try {
            const resp = await fetch('/api/check-ats', { method: 'POST', body: formData });
            const data = await resp.json();
            if (data.error) { alert(data.error); return; }

            renderATSResults(data);
            document.getElementById('checkerUploadSection').style.display = 'none';
            document.getElementById('checkerResultSection').style.display = 'block';
        } catch (err) {
            console.error(err);
            alert('ATS check failed. Is the backend running?');
        } finally {
            btnText.innerText = 'Check My Resume →';
            btn.disabled = false;
        }
    });
}

function renderATSResults(data) {
    const score = data.finalScore;
    
    // Animate circular score
    const circle = document.getElementById('mainScoreCircle');
    const text = document.getElementById('mainScoreText');
    const gradeLetter = document.getElementById('gradeLetter');

    let grade, gradeColor;
    if (score >= 90) { grade = 'A'; gradeColor = 'var(--success)'; }
    else if (score >= 75) { grade = 'B'; gradeColor = 'var(--success)'; }
    else if (score >= 60) { grade = 'C'; gradeColor = 'var(--warning)'; }
    else if (score >= 40) { grade = 'D'; gradeColor = 'var(--warning)'; }
    else { grade = 'F'; gradeColor = 'var(--danger)'; }

    gradeLetter.innerText = grade;
    gradeLetter.style.color = gradeColor;

    setTimeout(() => {
        circle.setAttribute('stroke-dasharray', `${score}, 100`);
        circle.style.stroke = gradeColor;
        text.textContent = score;
        text.style.fill = gradeColor;
    }, 200);

    // Render breakdown cards
    const container = document.getElementById('breakdownContainer');
    container.innerHTML = data.breakdown.map(item => {
        const statusClass = item.status;
        const scoreClass = item.status;
        const statusIcon = item.status === 'pass' 
            ? '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="var(--success)" stroke-width="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline></svg>'
            : item.status === 'warning'
            ? '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="var(--warning)" stroke-width="2"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path><line x1="12" y1="9" x2="12" y2="13"></line><line x1="12" y1="17" x2="12.01" y2="17"></line></svg>'
            : '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="var(--danger)" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="15" y1="9" x2="9" y2="15"></line><line x1="9" y1="9" x2="15" y2="15"></line></svg>';

        const issuesHtml = item.issues.length > 0
            ? item.issues.map(issue => `
                <div class="issue-item">
                    <span class="issue-icon">⚠️</span>
                    <span>${issue} <strong style="color: var(--danger);">(-${item.scoreLost} pts)</strong></span>
                </div>
            `).join('')
            : `<div class="issue-item"><span class="issue-icon">✅</span><span>No issues found. Great job!</span></div>`;

        return `
            <div class="breakdown-card status-${statusClass}">
                <div class="breakdown-header">
                    <div style="display: flex; align-items: center; gap: 8px;">
                        ${statusIcon}
                        <span class="breakdown-title">${item.section}</span>
                    </div>
                    <span class="breakdown-score ${scoreClass}">${item.earned} / ${item.maxScore}</span>
                </div>
                ${issuesHtml}
            </div>
        `;
    }).join('');
}


// ==================== SHARED UTILITIES ====================
function setupDropZone(dropZoneId, fileInputId, contentId) {
    const dropZone = document.getElementById(dropZoneId);
    const fileInput = document.getElementById(fileInputId);
    const content = document.getElementById(contentId);
    if (!dropZone || !fileInput) return;

    dropZone.addEventListener('dragover', (e) => { e.preventDefault(); dropZone.classList.add('dragover'); });
    dropZone.addEventListener('dragleave', () => { dropZone.classList.remove('dragover'); });
    dropZone.addEventListener('drop', (e) => {
        e.preventDefault(); dropZone.classList.remove('dragover');
        if (e.dataTransfer.files.length > 0) {
            fileInput.files = e.dataTransfer.files;
            showFileSelected(content, e.dataTransfer.files[0].name);
        }
    });
    fileInput.addEventListener('change', () => {
        if (fileInput.files.length > 0) showFileSelected(content, fileInput.files[0].name);
    });
}

function showFileSelected(contentEl, filename) {
    contentEl.innerHTML = `
        <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="var(--success)" stroke-width="2" style="margin-bottom: 16px;">
            <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline>
        </svg>
        <p style="font-weight: bold; color: var(--text-primary);">${filename}</p>
        <p style="font-size: 0.9rem; color: var(--text-secondary);">Click to change file</p>
    `;
}


// ==================== PDF EXPORT ====================
window.exportPDF = async function() {
    await generatePDF('resumePreview', 'resume.pdf');
};

window.exportUpgradedPDF = async function() {
    await generatePDF('upgradedResumePreview', 'upgraded_resume.pdf');
};

async function generatePDF(elementId, filename) {
    const element = document.getElementById(elementId);
    if (!element) return;
    try {
        const canvas = await html2canvas(element, { scale: 2 });
        const data = canvas.toDataURL('image/png');
        const { jsPDF } = window.jspdf;
        const pdf = new jsPDF({ orientation: 'portrait', unit: 'mm', format: 'a4' });
        const imgProps = pdf.getImageProperties(data);
        const pdfWidth = pdf.internal.pageSize.getWidth();
        const pdfHeight = (imgProps.height * pdfWidth) / imgProps.width;
        pdf.addImage(data, 'PNG', 0, 0, pdfWidth, pdfHeight);
        pdf.save(filename);
    } catch (err) {
        console.error(err);
        alert('Failed to generate PDF');
    }
}

window.saveResume = async function() {
    const data = {
        personalInfo: {
            fullName: document.getElementById('editName')?.value,
            title: document.getElementById('editTitle')?.value,
            email: document.getElementById('editEmail')?.value,
            phone: document.getElementById('editPhone')?.value
        },
        summary: document.getElementById('editSummary')?.value,
        skills: document.getElementById('editSkills')?.value,
        projects: projectsData,
        experience: experienceData,
        education: educationData
    };
    try {
        const resp = await fetch('/api/save-resume', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        if (resp.ok) alert("Resume saved to database!");
    } catch (e) { console.error(e); alert("Failed to save."); }
};
