// Main JavaScript file for Ad Performance Analysis System

// Global variables
let currentAnalysis = null;
let performanceChart = null;

// Initialize application
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

function initializeApp() {
    // Check for existing analysis data
    checkForExistingAnalysis();
    
    // Initialize any global event listeners
    initializeEventListeners();
    
    // Initialize tooltips and popovers if Bootstrap is available
    if (typeof bootstrap !== 'undefined') {
        initializeBootstrapComponents();
    }
}

function initializeEventListeners() {
    // Global event listeners can be added here
    console.log('Application initialized');
}

function initializeBootstrapComponents() {
    // Initialize tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Initialize popovers
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
}

function checkForExistingAnalysis() {
    // Check localStorage for existing analysis
    const storedAnalysis = localStorage.getItem('lastAnalysis');
    if (storedAnalysis) {
        try {
            currentAnalysis = JSON.parse(storedAnalysis);
            updateDashboardWithAnalysis(currentAnalysis);
        } catch (e) {
            console.error('Error parsing stored analysis:', e);
            localStorage.removeItem('lastAnalysis');
        }
    }
}

function updateDashboardWithAnalysis(analysis) {
    if (!analysis || !analysis.summary) {
        return;
    }
    
    const summary = analysis.summary;
    
    // Update performance score
    updatePerformanceScore(summary.performance_score);
    
    // Update alert count
    updateAlertCount(summary.alerts);
    
    // Update recommendation count
    updateRecommendationCount(summary.recommendations);
    
    // Update last analysis timestamp
    updateLastAnalysisTime(summary.upload_timestamp);
    
    // Update performance chart
    updatePerformanceChart(summary);
    
    // Update alerts container
    updateAlertsContainer(summary.alerts);
    
    // Update top performers
    updateTopPerformers(summary.top_performers_count);
    
    // Update recommendations
    updateRecommendationsContainer(summary.recommendations);
    
    // Hide welcome message
    hideWelcomeMessage();
}

function updatePerformanceScore(score) {
    const scoreElement = document.getElementById('performance-score');
    if (!scoreElement) return;
    
    if (score && score > 0) {
        let scoreClass = 'score-fair';
        let scoreText = score;
        
        if (score >= 80) {
            scoreClass = 'score-excellent';
            scoreText = `${score} - Excellent`;
        } else if (score >= 60) {
            scoreClass = 'score-good';
            scoreText = `${score} - Good`;
        } else if (score >= 40) {
            scoreClass = 'score-fair';
            scoreText = `${score} - Fair`;
        } else {
            scoreClass = 'score-poor';
            scoreText = `${score} - Poor`;
        }
        
        scoreElement.innerHTML = `<span class="${scoreClass}">${scoreText}</span>`;
    }
}

function updateAlertCount(alerts) {
    const alertElement = document.getElementById('active-alerts');
    if (!alertElement) return;
    
    if (alerts && alerts.total_alerts > 0) {
        alertElement.innerHTML = `<span class="text-danger">${alerts.total_alerts}</span>`;
    } else {
        alertElement.innerHTML = '<span class="text-success">0</span>';
    }
}

function updateRecommendationCount(recommendations) {
    const recElement = document.getElementById('recommendations-count');
    if (!recElement) return;
    
    if (recommendations && recommendations.total_recommendations > 0) {
        recElement.innerHTML = `<span class="text-info">${recommendations.total_recommendations}</span>`;
    } else {
        recElement.innerHTML = '<span class="text-muted">0</span>';
    }
}

function updateLastAnalysisTime(timestamp) {
    const timeElement = document.getElementById('last-analysis');
    if (!timeElement) return;
    
    if (timestamp) {
        const date = new Date(timestamp);
        const formattedDate = date.toLocaleDateString() + ' ' + date.toLocaleTimeString();
        timeElement.innerHTML = formattedDate;
    }
}

function updatePerformanceChart(summary) {
    // This would update the performance chart with actual data
    // For now, we'll just log the summary
    console.log('Updating performance chart with:', summary);
}

function updateAlertsContainer(alerts) {
    const container = document.getElementById('alerts-container');
    if (!container) return;
    
    if (alerts && alerts.total_alerts > 0) {
        // Create alerts display
        let alertsHTML = '';
        
        // Show critical alerts first
        if (alerts.critical_count > 0) {
            alertsHTML += `
                <div class="alert alert-critical mb-2">
                    <i class="fas fa-exclamation-triangle me-2"></i>
                    <strong>${alerts.critical_count} Critical</strong> alerts require immediate attention
                </div>
            `;
        }
        
        // Show high priority alerts
        if (alerts.high_count > 0) {
            alertsHTML += `
                <div class="alert alert-high mb-2">
                    <i class="fas fa-exclamation-circle me-2"></i>
                    <strong>${alerts.high_count} High</strong> priority alerts
                </div>
            `;
        }
        
        // Show total count
        alertsHTML += `
            <div class="text-center mt-3">
                <a href="#" class="btn btn-sm btn-outline-primary">
                    View All ${alerts.total_alerts} Alerts
                </a>
            </div>
        `;
        
        container.innerHTML = alertsHTML;
    }
}

function updateTopPerformers(count) {
    const container = document.getElementById('top-performers-container');
    if (!container) return;
    
    if (count && count > 0) {
        container.innerHTML = `
            <div class="text-center">
                <i class="fas fa-trophy fa-3x text-warning mb-3"></i>
                <h5>${count} Top Performing Ad Units</h5>
                <p class="text-muted">Analysis complete - view detailed results</p>
                <a href="#" class="btn btn-primary btn-sm">View Details</a>
            </div>
        `;
    }
}

function updateRecommendationsContainer(recommendations) {
    const container = document.getElementById('recommendations-container');
    if (!container) return;
    
    if (recommendations && recommendations.total_recommendations > 0) {
        container.innerHTML = `
            <div class="text-center">
                <i class="fas fa-lightbulb fa-3x text-info mb-3"></i>
                <h5>${recommendations.total_recommendations} Recommendations</h5>
                <p class="text-muted">Optimization suggestions available</p>
                <a href="#" class="btn btn-info btn-sm">View All</a>
            </div>
        `;
    }
}

function hideWelcomeMessage() {
    const welcomeSection = document.getElementById('welcome-section');
    if (welcomeSection) {
        welcomeSection.style.display = 'none';
    }
}

// Utility functions
function formatCurrency(amount, currency = 'USD') {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: currency
    }).format(amount);
}

function formatPercentage(value, decimals = 2) {
    return (value * 100).toFixed(decimals) + '%';
}

function formatNumber(value) {
    return new Intl.NumberFormat('en-US').format(value);
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    });
}

function formatDateTime(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Alert severity mapping
function getSeverityClass(severity) {
    const severityMap = {
        'critical': 'alert-critical',
        'high': 'alert-high',
        'medium': 'alert-medium',
        'low': 'alert-low'
    };
    return severityMap[severity] || 'alert-medium';
}

function getSeverityIcon(severity) {
    const iconMap = {
        'critical': 'fas fa-exclamation-triangle',
        'high': 'fas fa-exclamation-circle',
        'medium': 'fas fa-info-circle',
        'low': 'fas fa-check-circle'
    };
    return iconMap[severity] || 'fas fa-info-circle';
}

// Performance score color mapping
function getScoreColor(score) {
    if (score >= 80) return 'text-success';
    if (score >= 60) return 'text-info';
    if (score >= 40) return 'text-warning';
    return 'text-danger';
}

// Export functions
function exportAnalysis(format = 'json') {
    if (!currentAnalysis) {
        alert('No analysis data available for export');
        return;
    }
    
    // This would typically make an API call to export the data
    console.log(`Exporting analysis in ${format} format`);
    
    if (format === 'json') {
        const dataStr = JSON.stringify(currentAnalysis, null, 2);
        const dataBlob = new Blob([dataStr], {type: 'application/json'});
        downloadBlob(dataBlob, `analysis_${Date.now()}.json`);
    }
}

function downloadBlob(blob, filename) {
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.style.display = 'none';
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
    document.body.removeChild(a);
}

// Chart utility functions
function createLineChart(canvasId, data, options = {}) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;
    
    const defaultOptions = {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
            y: {
                beginAtZero: true
            }
        },
        plugins: {
            legend: {
                display: true
            }
        }
    };
    
    const chartOptions = { ...defaultOptions, ...options };
    
    return new Chart(ctx, {
        type: 'line',
        data: data,
        options: chartOptions
    });
}

function createBarChart(canvasId, data, options = {}) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;
    
    const defaultOptions = {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
            y: {
                beginAtZero: true
            }
        }
    };
    
    const chartOptions = { ...defaultOptions, ...options };
    
    return new Chart(ctx, {
        type: 'bar',
        data: data,
        options: chartOptions
    });
}

// Error handling
function showError(message, duration = 5000) {
    // Create error notification
    const errorDiv = document.createElement('div');
    errorDiv.className = 'alert alert-danger alert-dismissible fade show position-fixed';
    errorDiv.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
    errorDiv.innerHTML = `
        <i class="fas fa-exclamation-triangle me-2"></i>
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(errorDiv);
    
    // Auto-remove after duration
    setTimeout(() => {
        if (errorDiv.parentNode) {
            errorDiv.parentNode.removeChild(errorDiv);
        }
    }, duration);
}

function showSuccess(message, duration = 3000) {
    // Create success notification
    const successDiv = document.createElement('div');
    successDiv.className = 'alert alert-success alert-dismissible fade show position-fixed';
    successDiv.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
    successDiv.innerHTML = `
        <i class="fas fa-check-circle me-2"></i>
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(successDiv);
    
    // Auto-remove after duration
    setTimeout(() => {
        if (successDiv.parentNode) {
            successDiv.parentNode.removeChild(successDiv);
        }
    }, duration);
}

// API utility functions
async function apiCall(endpoint, options = {}) {
    try {
        const response = await fetch(endpoint, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('API call failed:', error);
        throw error;
    }
}

// Local storage utilities
function saveToLocalStorage(key, data) {
    try {
        localStorage.setItem(key, JSON.stringify(data));
    } catch (error) {
        console.error('Error saving to localStorage:', error);
    }
}

function getFromLocalStorage(key) {
    try {
        const item = localStorage.getItem(key);
        return item ? JSON.parse(item) : null;
    } catch (error) {
        console.error('Error reading from localStorage:', error);
        return null;
    }
}

function removeFromLocalStorage(key) {
    try {
        localStorage.removeItem(key);
    } catch (error) {
        console.error('Error removing from localStorage:', error);
    }
}