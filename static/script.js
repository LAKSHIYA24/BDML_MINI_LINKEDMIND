// Global variables
let currentAnalysis = null;
let typingTimeout = null;

// DOM Content Loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

// Initialize the application
function initializeApp() {
    // Initialize dashboard navigation
    if (document.querySelector('.dashboard-nav')) {
        initializeDashboardNav();
    }
    
    // Initialize file upload
    if (document.getElementById('uploadArea')) {
        initializeFileUpload();
    }
    
    // Initialize password strength checker
    if (document.getElementById('password')) {
        initializePasswordStrength();
    }
    
    // Initialize history section
    if (document.getElementById('historyList')) {
        loadHistory();
    }
    
    // Initialize profile stats
    if (document.getElementById('totalAnalyses')) {
        loadProfileStats();
    }
    
    // Add smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

// Dashboard Navigation
function initializeDashboardNav() {
    const navLinks = document.querySelectorAll('.dashboard-nav .nav-link');
    const sections = document.querySelectorAll('.dashboard-section');
    
    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            
            // Remove active class from all links and sections
            navLinks.forEach(l => l.classList.remove('active'));
            sections.forEach(s => s.classList.remove('active'));
            
            // Add active class to clicked link
            this.classList.add('active');
            
            // Show corresponding section
            const targetId = this.getAttribute('href').substring(1);
            const targetSection = document.getElementById(targetId);
            if (targetSection) {
                targetSection.classList.add('active');
            }
        });
    });
}

// File Upload Functionality
function initializeFileUpload() {
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');
    const uploadProgress = document.getElementById('uploadProgress');
    const resultsContainer = document.getElementById('resultsContainer');
    
    // Click to upload
    uploadArea.addEventListener('click', () => {
        fileInput.click();
    });
    
    // Drag and drop
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });
    
    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });
    
    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFileUpload(files[0]);
        }
    });
    
    // File input change
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileUpload(e.target.files[0]);
        }
    });
    
    // Regenerate bio button
    const regenerateBioBtn = document.getElementById('regenerateBio');
    if (regenerateBioBtn) {
        regenerateBioBtn.addEventListener('click', regenerateBio);
    }
    
    // New analysis button
    const newAnalysisBtn = document.getElementById('newAnalysis');
    if (newAnalysisBtn) {
        newAnalysisBtn.addEventListener('click', resetUpload);
    }

    // Save results button
    const saveBtn = document.getElementById('saveResults');
    if (saveBtn) {
        saveBtn.addEventListener('click', saveCurrentAnalysis);
    }

    // Export data button (in profile section)
    const exportButtons = document.querySelectorAll('.profile-actions .btn.btn-outline');
    exportButtons.forEach(btn => {
        if (btn.innerText.toLowerCase().includes('export')) {
            btn.addEventListener('click', exportHistoryCsv);
        }
    });
}

// Handle file upload
function handleFileUpload(file) {
    // Validate file
    if (!validateFile(file)) {
        return;
    }
    
    // Show progress
    showUploadProgress();
    
    // Create FormData
    const formData = new FormData();
    formData.append('file', file);
    
    // Simulate progress
    simulateProgress();
    
    // Upload file
    fetch('/upload', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        hideUploadProgress();
        
        if (data.success) {
            currentAnalysis = data;
            showResults(data);
        } else {
            showError(data.error || 'An error occurred while processing your resume');
        }
    })
    .catch(error => {
        hideUploadProgress();
        showError('Network error. Please try again.');
        console.error('Upload error:', error);
    });
}

// Validate file
function validateFile(file) {
    const allowedTypes = ['application/pdf', 'text/plain'];
    const maxSize = 16 * 1024 * 1024; // 16MB
    
    if (!allowedTypes.includes(file.type) && !file.name.toLowerCase().endsWith('.pdf') && !file.name.toLowerCase().endsWith('.txt')) {
        showError('Please upload a PDF or TXT file only.');
        return false;
    }
    
    if (file.size > maxSize) {
        showError('File size must be less than 16MB.');
        return false;
    }
    
    return true;
}

// Show upload progress
function showUploadProgress() {
    const uploadArea = document.getElementById('uploadArea');
    const uploadProgress = document.getElementById('uploadProgress');
    
    uploadArea.style.display = 'none';
    uploadProgress.style.display = 'block';
}

// Hide upload progress
function hideUploadProgress() {
    const uploadArea = document.getElementById('uploadArea');
    const uploadProgress = document.getElementById('uploadProgress');
    
    uploadArea.style.display = 'block';
    uploadProgress.style.display = 'none';
}

// Simulate progress
function simulateProgress() {
    const progressFill = document.getElementById('progressFill');
    const progressPercentage = document.querySelector('.progress-percentage');
    const progressText = document.getElementById('progressText');
    
    const steps = [
        { percent: 20, text: 'Extracting text from resume...' },
        { percent: 40, text: 'Analyzing skills and experience...' },
        { percent: 60, text: 'Running ML models...' },
        { percent: 80, text: 'Generating job predictions...' },
        { percent: 95, text: 'Creating professional bio...' },
        { percent: 100, text: 'Analysis complete!' }
    ];
    
    let currentStep = 0;
    
    const updateProgress = () => {
        if (currentStep < steps.length) {
            const step = steps[currentStep];
            progressFill.style.width = step.percent + '%';
            progressPercentage.textContent = step.percent + '%';
            progressText.textContent = step.text;
            currentStep++;
            setTimeout(updateProgress, 800);
        }
    };
    
    updateProgress();
}

// Show results
function showResults(data) {
    const resultsContainer = document.getElementById('resultsContainer');
    const jobPredictions = document.getElementById('jobPredictions');
    const generatedBio = document.getElementById('generatedBio');
    const processingTime = document.getElementById('processingTime');
    const tokensProcessed = document.getElementById('tokensProcessed');
    
    // Show results container
    resultsContainer.style.display = 'block';
    
    // Update processing info
    processingTime.textContent = `Processing time: ${data.processing_time}s`;
    tokensProcessed.textContent = `Tokens processed: ${data.tokens_processed}`;
    
    // Populate job predictions
    jobPredictions.innerHTML = '';
    data.predicted_roles.forEach((role, index) => {
        const predictionDiv = document.createElement('div');
        predictionDiv.className = 'job-prediction';
        predictionDiv.innerHTML = `
            <div class="job-rank">${index + 1}</div>
            <div class="job-info">
                <div class="job-title">${role.role}</div>
                <div class="job-confidence">${role.confidence}% confidence</div>
            </div>
            <div class="job-progress">
                <div class="job-progress-fill" style="width: ${role.confidence}%"></div>
            </div>
        `;
        jobPredictions.appendChild(predictionDiv);
    });
    
    // Animate job predictions
    animateJobPredictions();
    
    // Type out bio
    typeText(generatedBio, data.generated_bio);
}

// Save current analysis
function saveCurrentAnalysis() {
    if (!currentAnalysis) {
        showError('No analysis to save');
        return;
    }
    
    const payload = {
        filename: 'uploaded_resume',
        predicted_roles: currentAnalysis.predicted_roles,
        generated_bio: currentAnalysis.generated_bio,
        processing_time: currentAnalysis.processing_time
    };
    
    fetch('/save_analysis', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
    })
    .then(r => r.json())
    .then(res => {
        if (res.success) {
            showSuccess('Analysis saved');
            loadHistory();
        } else {
            showError(res.error || 'Failed to save analysis');
        }
    })
    .catch(() => showError('Network error while saving analysis'));
}

// Export history as CSV
function exportHistoryCsv() {
    const url = '/export?format=csv';
    const a = document.createElement('a');
    a.href = url;
    a.download = 'linkedmind_history.csv';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
}

// Animate job predictions
function animateJobPredictions() {
    const predictions = document.querySelectorAll('.job-prediction');
    predictions.forEach((prediction, index) => {
        prediction.style.opacity = '0';
        prediction.style.transform = 'translateY(20px)';
        
        setTimeout(() => {
            prediction.style.transition = 'all 0.5s ease';
            prediction.style.opacity = '1';
            prediction.style.transform = 'translateY(0)';
        }, index * 200);
    });
}

// Type text effect
function typeText(element, text) {
    element.textContent = '';
    element.style.opacity = '1';
    
    let i = 0;
    const typeInterval = setInterval(() => {
        if (i < text.length) {
            element.textContent += text.charAt(i);
            i++;
        } else {
            clearInterval(typeInterval);
        }
    }, 30);
}

// Regenerate bio
function regenerateBio() {
    if (!currentAnalysis || !currentAnalysis.predicted_roles.length) {
        showError('No analysis data available');
        return;
    }
    
    const regenerateBtn = document.getElementById('regenerateBio');
    const generatedBio = document.getElementById('generatedBio');
    
    // Show loading state
    regenerateBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Generating...';
    regenerateBtn.disabled = true;
    
    // Get top role and skills
    const topRole = currentAnalysis.predicted_roles[0].role;
    const skills = extractSkillsFromBio(generatedBio.textContent);
    
    // Call API
    fetch('/generate_bio', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            role: topRole,
            skills: skills
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            typeText(generatedBio, data.generated_bio);
        } else {
            showError(data.error || 'Error generating bio');
        }
    })
    .catch(error => {
        showError('Network error. Please try again.');
        console.error('Bio generation error:', error);
    })
    .finally(() => {
        // Reset button
        regenerateBtn.innerHTML = '<i class="fas fa-sync"></i> Re-generate';
        regenerateBtn.disabled = false;
    });
}

// Extract skills from bio text
function extractSkillsFromBio(bioText) {
    // Simple keyword extraction - in a real app, you'd use more sophisticated NLP
    const commonSkills = [
        'python', 'javascript', 'react', 'angular', 'vue', 'node.js',
        'sql', 'mysql', 'postgresql', 'mongodb',
        'aws', 'azure', 'docker', 'kubernetes',
        'machine learning', 'data science', 'analytics',
        'html', 'css', 'bootstrap', 'git'
    ];
    
    const foundSkills = commonSkills.filter(skill => 
        bioText.toLowerCase().includes(skill.toLowerCase())
    );
    
    return foundSkills.join(', ');
}

// Reset upload
function resetUpload() {
    const uploadArea = document.getElementById('uploadArea');
    const uploadProgress = document.getElementById('uploadProgress');
    const resultsContainer = document.getElementById('resultsContainer');
    const fileInput = document.getElementById('fileInput');
    
    // Reset all elements
    uploadArea.style.display = 'block';
    uploadProgress.style.display = 'none';
    resultsContainer.style.display = 'none';
    fileInput.value = '';
    
    // Clear current analysis
    currentAnalysis = null;
}

// Password strength checker
function initializePasswordStrength() {
    const passwordInput = document.getElementById('password');
    const strengthFill = document.getElementById('strength-fill');
    const strengthText = document.getElementById('strength-text');
    
    if (!passwordInput || !strengthFill || !strengthText) return;
    
    passwordInput.addEventListener('input', function() {
        const password = this.value;
        const strength = calculatePasswordStrength(password);
        
        // Update strength bar
        strengthFill.style.width = strength.percentage + '%';
        strengthFill.style.backgroundColor = strength.color;
        
        // Update strength text
        strengthText.textContent = strength.text;
        strengthText.style.color = strength.color;
    });
}

// Calculate password strength
function calculatePasswordStrength(password) {
    let score = 0;
    let feedback = [];
    
    // Length check
    if (password.length >= 8) {
        score += 25;
    } else {
        feedback.push('At least 8 characters');
    }
    
    // Lowercase check
    if (/[a-z]/.test(password)) {
        score += 25;
    } else {
        feedback.push('Lowercase letters');
    }
    
    // Uppercase check
    if (/[A-Z]/.test(password)) {
        score += 25;
    } else {
        feedback.push('Uppercase letters');
    }
    
    // Number check
    if (/\d/.test(password)) {
        score += 25;
    } else {
        feedback.push('Numbers');
    }
    
    // Determine strength level
    if (score === 0) {
        return { percentage: 0, color: '#dc3545', text: 'Very Weak' };
    } else if (score <= 25) {
        return { percentage: 25, color: '#dc3545', text: 'Weak' };
    } else if (score <= 50) {
        return { percentage: 50, color: '#ffc107', text: 'Fair' };
    } else if (score <= 75) {
        return { percentage: 75, color: '#17a2b8', text: 'Good' };
    } else {
        return { percentage: 100, color: '#28a745', text: 'Strong' };
    }
}

// Toggle password visibility
function togglePassword(inputId) {
    const input = document.getElementById(inputId);
    const toggle = input.parentNode.querySelector('.password-toggle i');
    
    if (input.type === 'password') {
        input.type = 'text';
        toggle.classList.remove('fa-eye');
        toggle.classList.add('fa-eye-slash');
    } else {
        input.type = 'password';
        toggle.classList.remove('fa-eye-slash');
        toggle.classList.add('fa-eye');
    }
}

// Load history
function loadHistory() {
    fetch('/history')
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            displayHistory(data.resumes);
        } else {
            console.error('Error loading history:', data.error);
        }
    })
    .catch(error => {
        console.error('History loading error:', error);
    });
}

// Display history
function displayHistory(resumes) {
    const historyList = document.getElementById('historyList');
    
    if (resumes.length === 0) {
        historyList.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-history"></i>
                <h3>No analysis history yet</h3>
                <p>Upload your first resume to see your analysis history here</p>
            </div>
        `;
        return;
    }
    
    historyList.innerHTML = '';
    
    resumes.forEach((resume, index) => {
        const historyItem = document.createElement('div');
        historyItem.className = 'history-item';
        
        const uploadDate = new Date(resume.uploaded_at).toLocaleDateString();
        const topRole = resume.predicted_roles[0];
        
        historyItem.innerHTML = `
            <div class="history-header">
                <div class="history-title">${resume.filename}</div>
                <div class="history-date">${uploadDate}</div>
            </div>
            <div class="history-content">
                <div class="history-roles">
                    <h4>Top Predictions:</h4>
                    ${resume.predicted_roles.slice(0, 3).map(role => `
                        <div class="history-role">
                            <span>${role.role}</span>
                            <span>${role.confidence}%</span>
                        </div>
                    `).join('')}
                </div>
                <div class="history-bio">
                    <h4>Generated Bio:</h4>
                    <p>${resume.generated_bio}</p>
                </div>
            </div>
        `;
        
        historyList.appendChild(historyItem);
    });
}

// Load profile stats
function loadProfileStats() {
    fetch('/history')
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            updateProfileStats(data.resumes);
        }
    })
    .catch(error => {
        console.error('Profile stats error:', error);
    });
}

// Update profile stats
function updateProfileStats(resumes) {
    const totalAnalyses = document.getElementById('totalAnalyses');
    const topRole = document.getElementById('topRole');
    const avgConfidence = document.getElementById('avgConfidence');
    
    if (resumes.length === 0) {
        totalAnalyses.textContent = '0';
        topRole.textContent = '-';
        avgConfidence.textContent = '0%';
        return;
    }
    
    // Total analyses
    totalAnalyses.textContent = resumes.length;
    
    // Most common top role
    const roleCounts = {};
    resumes.forEach(resume => {
        if (resume.predicted_roles.length > 0) {
            const role = resume.predicted_roles[0].role;
            roleCounts[role] = (roleCounts[role] || 0) + 1;
        }
    });
    
    const mostCommonRole = Object.keys(roleCounts).reduce((a, b) => 
        roleCounts[a] > roleCounts[b] ? a : b, 'N/A'
    );
    topRole.textContent = mostCommonRole;
    
    // Average confidence
    let totalConfidence = 0;
    let count = 0;
    
    resumes.forEach(resume => {
        if (resume.predicted_roles.length > 0) {
            totalConfidence += resume.predicted_roles[0].confidence;
            count++;
        }
    });
    
    const average = count > 0 ? Math.round(totalConfidence / count) : 0;
    avgConfidence.textContent = average + '%';
}

// Show error message
function showError(message) {
    // Create error notification
    const errorDiv = document.createElement('div');
    errorDiv.className = 'flash-message flash-error';
    errorDiv.innerHTML = `
        <i class="fas fa-exclamation-circle"></i>
        ${message}
    `;
    
    // Insert at top of page
    const container = document.querySelector('.container') || document.body;
    container.insertBefore(errorDiv, container.firstChild);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        errorDiv.remove();
    }, 5000);
}

// Show success message
function showSuccess(message) {
    const successDiv = document.createElement('div');
    successDiv.className = 'flash-message flash-success';
    successDiv.innerHTML = `
        <i class="fas fa-check-circle"></i>
        ${message}
    `;
    
    const container = document.querySelector('.container') || document.body;
    container.insertBefore(successDiv, container.firstChild);
    
    setTimeout(() => {
        successDiv.remove();
    }, 5000);
}

// Utility function to format file size
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// Utility function to debounce
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Add some interactive animations
document.addEventListener('DOMContentLoaded', function() {
    // Animate feature cards on scroll
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
            }
        });
    }, observerOptions);
    
    // Observe feature cards
    document.querySelectorAll('.feature-card').forEach(card => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        card.style.transition = 'all 0.6s ease';
        observer.observe(card);
    });
    
    // Observe step cards
    document.querySelectorAll('.step').forEach(step => {
        step.style.opacity = '0';
        step.style.transform = 'translateX(-20px)';
        step.style.transition = 'all 0.6s ease';
        observer.observe(step);
    });
});
