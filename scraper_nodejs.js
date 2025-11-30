/**
 * Node.js Job Scraper with Puppeteer
 * Professional scraper for dynamic job sites requiring JavaScript rendering
 */

const puppeteer = require('puppeteer');
const axios = require('axios');
const cheerio = require('cheerio');
const sqlite3 = require('sqlite3').verbose();
const path = require('path');
require('dotenv').config();

class JobScraperNode {
    constructor(sourceName) {
        this.sourceName = sourceName;
        this.jobsFound = 0;
        this.jobsSaved = 0;
        this.browser = null;
        this.db = null;
    }

    async initialize() {
        console.log('🚀 Initializing Node.js scraper...');

        // Initialize database connection
        const dbPath = path.join(__dirname, 'jobs.db');
        this.db = new sqlite3.Database(dbPath);

        // Launch browser
        this.browser = await puppeteer.launch({
            headless: 'new',
            args: [
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-dev-shm-usage',
                '--disable-gpu'
            ]
        });

        console.log('✓ Browser initialized');
    }

    async scrapeWithPuppeteer(url, selectors) {
        /**
         * Scrape dynamic website using Puppeteer
         * @param {string} url - Target URL
         * @param {object} selectors - CSS selectors for job elements
         */
        console.log(`🔍 Scraping with Puppeteer: ${url}`);

        const page = await this.browser.newPage();

        // Set user agent
        await page.setUserAgent(
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        );

        try {
            // Navigate to page
            await page.goto(url, {
                waitUntil: 'networkidle2',
                timeout: 30000
            });

            // Wait for job listings to load
            if (selectors.jobCard) {
                await page.waitForSelector(selectors.jobCard, { timeout: 10000 });
            }

            // Extract job data
            const jobs = await page.evaluate((selectors) => {
                const jobCards = document.querySelectorAll(selectors.jobCard);
                const results = [];

                jobCards.forEach((card, index) => {
                    if (index >= 20) return; // Limit to 20 jobs

                    try {
                        const title = card.querySelector(selectors.title)?.innerText || '';
                        const company = card.querySelector(selectors.company)?.innerText || 'Unknown';
                        const location = card.querySelector(selectors.location)?.innerText || 'Remote';
                        const linkElem = card.querySelector(selectors.link);
                        const link = linkElem ? linkElem.href : window.location.href;

                        if (title) {
                            results.push({
                                title: title.trim(),
                                company: company.trim(),
                                location: location.trim(),
                                url: link,
                                description: card.innerText.substring(0, 500)
                            });
                        }
                    } catch (e) {
                        console.error('Error parsing job card:', e);
                    }
                });

                return results;
            }, selectors);

            console.log(`Found ${jobs.length} jobs`);

            // Save jobs
            for (const job of jobs) {
                await this.saveJob(job);
                this.jobsFound++;
            }

        } catch (error) {
            console.error('Puppeteer scraping error:', error.message);
        } finally {
            await page.close();
        }
    }

    async scrapeWithAxios(url) {
        /**
         * Scrape static website using Axios + Cheerio
         * Faster for sites that don't require JS rendering
         */
        console.log(`🔍 Scraping with Axios: ${url}`);

        try {
            const response = await axios.get(url, {
                headers: {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                },
                timeout: 10000
            });

            const $ = cheerio.load(response.data);

            // Example: Generic scraping
            const jobs = [];
            $('div[class*="job"], article[class*="job"]').each((i, elem) => {
                if (i >= 20) return false; // Limit to 20

                const $elem = $(elem);
                const title = $elem.find('h2, h3, a[class*="title"]').first().text().trim();
                const company = $elem.find('[class*="company"]').first().text().trim();
                const location = $elem.find('[class*="location"]').first().text().trim();
                const link = $elem.find('a').first().attr('href') || url;

                if (title) {
                    jobs.push({
                        title,
                        company: company || 'Unknown',
                        location: location || 'Remote',
                        url: link.startsWith('http') ? link : `${url}${link}`,
                        description: $elem.text().substring(0, 500)
                    });
                }
            });

            console.log(`Found ${jobs.length} jobs`);

            for (const job of jobs) {
                await this.saveJob(job);
                this.jobsFound++;
            }

        } catch (error) {
            console.error('Axios scraping error:', error.message);
        }
    }

    extractTechnologies(text) {
        /**
         * Extract technology keywords from job text
         */
        const techKeywords = [
            'python', 'javascript', 'java', 'react', 'node.js', 'nodejs',
            'vue', 'angular', 'typescript', 'docker', 'kubernetes', 'aws',
            'azure', 'gcp', 'sql', 'mongodb', 'postgresql', 'flask',
            'django', 'fastapi', 'express', 'spring', 'git', 'ci/cd'
        ];

        const textLower = text.toLowerCase();
        const found = techKeywords.filter(tech => textLower.includes(tech));
        return [...new Set(found)].slice(0, 10).join(',');
    }

    async saveJob(jobData) {
        /**
         * Save job to SQLite database
         */
        return new Promise((resolve, reject) => {
            const technologies = this.extractTechnologies(
                `${jobData.title} ${jobData.description || ''}`
            );
            const isRemote = /remote|remoto|home/i.test(
                `${jobData.location} ${jobData.description || ''}`
            );

            const sql = `
                INSERT OR IGNORE INTO job (
                    title, company, location, description, url,
                    source, technologies, remote, posted_date, scraped_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now'), datetime('now'))
            `;

            this.db.run(
                sql,
                [
                    jobData.title,
                    jobData.company,
                    jobData.location,
                    jobData.description || '',
                    jobData.url,
                    this.sourceName,
                    technologies,
                    isRemote ? 1 : 0
                ],
                (err) => {
                    if (err) {
                        if (!err.message.includes('UNIQUE constraint')) {
                            console.error('DB error:', err.message);
                        }
                        reject(err);
                    } else {
                        this.jobsSaved++;
                        console.log(`✓ Saved: ${jobData.title} at ${jobData.company}`);
                        resolve();
                    }
                }
            );
        });
    }

    async createSampleData() {
        /**
         * Create sample job data for demonstration
         */
        console.log('📝 Creating sample job data...');

        const sampleJobs = [
            {
                title: 'Node.js Backend Developer',
                company: 'StartupHub',
                location: 'Valencia, Spain',
                description: 'Seeking experienced Node.js developer for building scalable APIs and microservices. Experience with Express, MongoDB, and Docker required.',
                url: `https://example.com/jobs/nodejs-backend-${Date.now()}`
            },
            {
                title: 'React Frontend Engineer',
                company: 'WebSolutions Pro',
                location: 'Remote',
                description: 'Join our team to build modern web applications with React, TypeScript, and Redux. Experience with Next.js is a plus.',
                url: `https://example.com/jobs/react-frontend-${Date.now() + 1}`
            },
            {
                title: 'Full Stack Developer (MERN)',
                company: 'Digital Innovators',
                location: 'Sevilla, Spain',
                description: 'Full Stack Developer needed for MERN stack projects. MongoDB, Express, React, Node.js experience required.',
                url: `https://example.com/jobs/fullstack-mern-${Date.now() + 2}`
            },
            {
                title: 'Cloud Solutions Architect',
                company: 'CloudFirst Tech',
                location: 'Remote',
                description: 'Design and implement cloud solutions using AWS, Azure, or GCP. Experience with Terraform and Kubernetes required.',
                url: `https://example.com/jobs/cloud-architect-${Date.now() + 3}`
            }
        ];

        for (const job of sampleJobs) {
            await this.saveJob(job);
            this.jobsFound++;
            await new Promise(resolve => setTimeout(resolve, 200)); // Small delay
        }

        console.log(`✅ Created ${sampleJobs.length} sample jobs`);
    }

    async logScraping(status, errorMessage = null) {
        /**
         * Log scraping activity
         */
        return new Promise((resolve, reject) => {
            const sql = `
                INSERT INTO scraper_log (
                    source, status, jobs_found, jobs_saved,
                    error_message, started_at, completed_at
                ) VALUES (?, ?, ?, ?, ?, datetime('now'), datetime('now'))
            `;

            this.db.run(
                sql,
                [
                    this.sourceName,
                    status,
                    this.jobsFound,
                    this.jobsSaved,
                    errorMessage
                ],
                (err) => {
                    if (err) reject(err);
                    else resolve();
                }
            );
        });
    }

    async close() {
        if (this.browser) {
            await this.browser.close();
        }
        if (this.db) {
            this.db.close();
        }
    }
}

// Main execution
async function main() {
    console.log('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━');
    console.log('   JOB SCRAPER - NODE.JS WITH PUPPETEER');
    console.log('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n');

    const scraper = new JobScraperNode('nodejs-demo');

    try {
        await scraper.initialize();

        // Demo mode: Create sample data
        // In production, use actual scraping:
        // await scraper.scrapeWithPuppeteer('https://example.com/jobs', {
        //     jobCard: '.job-card',
        //     title: '.job-title',
        //     company: '.company-name',
        //     location: '.location',
        //     link: 'a'
        // });

        await scraper.createSampleData();

        await scraper.logScraping('success');

        console.log('\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━');
        console.log(`✅ SCRAPING COMPLETED`);
        console.log(`   Jobs Found: ${scraper.jobsFound}`);
        console.log(`   Jobs Saved: ${scraper.jobsSaved}`);
        console.log('━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n');

    } catch (error) {
        console.error('\n❌ Scraping failed:', error.message);
        await scraper.logScraping('error', error.message);
    } finally {
        await scraper.close();
    }
}

// Run if called directly
if (require.main === module) {
    main().catch(console.error);
}

module.exports = JobScraperNode;
