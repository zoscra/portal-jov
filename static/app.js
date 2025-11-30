// Job Scraper Dashboard - Frontend JavaScript

const API_BASE = window.location.origin;
let currentPage = 1;
let totalPages = 1;
let currentSearch = '';
let currentFilters = {};

// Load stats on page load
async function loadStats() {
    try {
        const response = await fetch(`${API_BASE}/api/stats`);
        const data = await response.json();

        document.getElementById('total-jobs').textContent = data.total_jobs || 0;
        document.getElementById('total-companies').textContent = data.total_companies || 0;
        document.getElementById('remote-jobs').textContent = data.remote_jobs || 0;
        document.getElementById('remote-percentage').textContent =
            `${data.remote_percentage || 0}%`;
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

// Load jobs
async function loadJobs(page = 1) {
    const container = document.getElementById('jobs-container');
    container.innerHTML = '<div class="loading">Loading jobs...</div>';

    try {
        let url = `${API_BASE}/api/jobs?page=${page}&per_page=10`;

        // Add filters
        if (currentFilters.source) {
            url += `&source=${currentFilters.source}`;
        }
        if (currentFilters.remote) {
            url += `&remote=true`;
        }

        const response = await fetch(url);
        const data = await response.json();

        currentPage = data.current_page;
        totalPages = data.pages;

        displayJobs(data.jobs);
        updatePagination();

    } catch (error) {
        console.error('Error loading jobs:', error);
        container.innerHTML = '<div class="loading">Error loading jobs</div>';
    }
}

// Search jobs
async function searchJobs() {
    const query = document.getElementById('search-input').value.trim();
    if (!query) {
        loadJobs(1);
        return;
    }

    const container = document.getElementById('jobs-container');
    container.innerHTML = '<div class="loading">Searching...</div>';

    try {
        const response = await fetch(`${API_BASE}/api/jobs/search?q=${encodeURIComponent(query)}`);
        const data = await response.json();

        currentSearch = query;
        currentPage = data.current_page;
        totalPages = data.pages;

        displayJobs(data.jobs);
        updatePagination();

    } catch (error) {
        console.error('Error searching jobs:', error);
        container.innerHTML = '<div class="loading">Error searching jobs</div>';
    }
}

// Display jobs
function displayJobs(jobs) {
    const container = document.getElementById('jobs-container');

    if (!jobs || jobs.length === 0) {
        container.innerHTML = '<div class="loading">No jobs found</div>';
        return;
    }

    container.innerHTML = jobs.map(job => `
        <div class="job-card">
            <div class="job-header">
                <div>
                    <div class="job-title">${escapeHtml(job.title)}</div>
                    <div class="job-company">${escapeHtml(job.company)}</div>
                </div>
                <div>
                    ${job.remote ? '<span class="remote-badge">Remote</span>' : ''}
                </div>
            </div>

            <div class="job-meta">
                <span>📍 ${escapeHtml(job.location || 'N/A')}</span>
                ${job.salary ? `<span>💰 ${escapeHtml(job.salary)}</span>` : ''}
                <span>🗓️ ${formatDate(job.scraped_at)}</span>
                <span class="source-badge">${escapeHtml(job.source)}</span>
            </div>

            ${job.description ? `
                <div style="margin: 10px 0; color: #666; font-size: 0.95rem;">
                    ${escapeHtml(job.description.substring(0, 200))}${job.description.length > 200 ? '...' : ''}
                </div>
            ` : ''}

            ${job.technologies && job.technologies.length > 0 ? `
                <div class="technologies">
                    ${job.technologies.map(tech =>
                        `<span class="tech-badge">${escapeHtml(tech)}</span>`
                    ).join('')}
                </div>
            ` : ''}

            <a href="${escapeHtml(job.url)}" target="_blank" class="job-link">
                View Job Details →
            </a>
        </div>
    `).join('');
}

// Filter jobs
function filterJobs() {
    const source = document.getElementById('source-filter').value;
    const remoteOnly = document.getElementById('remote-filter').checked;

    currentFilters = {
        source: source || null,
        remote: remoteOnly
    };

    loadJobs(1);
}

// Pagination
function updatePagination() {
    document.getElementById('page-info').textContent = `Page ${currentPage} of ${totalPages}`;
    document.getElementById('prev-btn').disabled = currentPage <= 1;
    document.getElementById('next-btn').disabled = currentPage >= totalPages;
}

function prevPage() {
    if (currentPage > 1) {
        loadJobs(currentPage - 1);
    }
}

function nextPage() {
    if (currentPage < totalPages) {
        loadJobs(currentPage + 1);
    }
}

// Utility functions
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatDate(dateString) {
    const date = new Date(dateString);
    const now = new Date();
    const diffTime = Math.abs(now - date);
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));

    if (diffDays === 0) return 'Today';
    if (diffDays === 1) return 'Yesterday';
    if (diffDays < 7) return `${diffDays} days ago`;
    return date.toLocaleDateString();
}

// Search on Enter key
document.addEventListener('DOMContentLoaded', () => {
    document.getElementById('search-input').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            searchJobs();
        }
    });

    // Initial load
    loadStats();
    loadJobs(1);
});
