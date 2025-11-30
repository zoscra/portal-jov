# 🚀 Professional Job Scraper - Full Stack

A professional job aggregator built with **Python Flask**, **Node.js**, and **Puppeteer** to demonstrate full-stack development skills for recruiters.

![Tech Stack](https://img.shields.io/badge/Python-3.11-blue)
![Flask](https://img.shields.io/badge/Flask-3.0-green)
![Node.js](https://img.shields.io/badge/Node.js-18-brightgreen)
![Puppeteer](https://img.shields.io/badge/Puppeteer-21-orange)
![Docker](https://img.shields.io/badge/Docker-Ready-blue)

## 🌟 Features

### Backend (Python Flask)
- ✅ RESTful API with comprehensive endpoints
- ✅ SQLAlchemy ORM with database models
- ✅ Flask-Migrate for database migrations
- ✅ CORS enabled for frontend integration
- ✅ Pagination and filtering support
- ✅ Search functionality with multiple criteria
- ✅ Error handling and logging

### Scrapers
- ✅ **Python Scraper**: BeautifulSoup + Requests for static sites
- ✅ **Node.js Scraper**: Puppeteer for dynamic JavaScript-rendered sites
- ✅ Technology keyword extraction
- ✅ Remote job detection
- ✅ Duplicate prevention
- ✅ Scraping activity logging

### Frontend
- ✅ Modern responsive dashboard
- ✅ Real-time statistics
- ✅ Job search and filtering
- ✅ Pagination
- ✅ Beautiful UI with gradients and animations

### DevOps
- ✅ Docker containerization
- ✅ Docker Compose for multi-service orchestration
- ✅ Environment configuration
- ✅ Production-ready setup with Gunicorn

## 📋 Architecture

```
┌─────────────────┐
│   Frontend      │
│   (HTML/CSS/JS) │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Flask API     │
│   (Python)      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐     ┌──────────────┐
│   SQLite DB     │◄────┤   Scrapers   │
│                 │     │ Python + Node│
└─────────────────┘     └──────────────┘
```

## 🛠️ Tech Stack

### Backend
- **Python 3.11**
- **Flask 3.0** - Web framework
- **SQLAlchemy** - ORM
- **Flask-Migrate** - Database migrations
- **Flask-CORS** - Cross-origin support
- **BeautifulSoup4** - HTML parsing
- **Requests** - HTTP library

### Scrapers
- **Node.js 18**
- **Puppeteer** - Headless browser automation
- **Cheerio** - jQuery-like HTML parsing
- **Axios** - HTTP client

### Database
- **SQLite** - Development database (easily upgradable to PostgreSQL)

### Frontend
- **Vanilla JavaScript** - No framework bloat
- **Modern CSS** - Gradients, animations, responsive
- **Fetch API** - Asynchronous data loading

### DevOps
- **Docker** - Containerization
- **Docker Compose** - Multi-container orchestration
- **Gunicorn** - WSGI HTTP server

## 🚀 Quick Start

### Using Docker (Recommended)

```bash
# Build and run with Docker Compose
docker-compose up --build

# Access the application
open http://localhost:5000
```

### Manual Setup

#### 1. Backend Setup (Python)

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env

# Initialize database
python -c "from app import app, db; app.app_context().push(); db.create_all()"

# Run Flask server
python app.py
```

#### 2. Node.js Scraper Setup

```bash
# Install Node.js dependencies
npm install

# Run scraper
node scraper_nodejs.js
```

#### 3. Python Scraper

```bash
# Run Python scraper (with Flask app context)
python scraper_python.py
```

## 📚 API Documentation

### Base URL
```
http://localhost:5000
```

### Endpoints

#### Get All Jobs
```http
GET /api/jobs?page=1&per_page=20&source=demo&remote=true
```

**Response:**
```json
{
  "jobs": [...],
  "total": 100,
  "pages": 5,
  "current_page": 1,
  "per_page": 20
}
```

#### Search Jobs
```http
GET /api/jobs/search?q=python&page=1
```

**Response:**
```json
{
  "jobs": [...],
  "total": 25,
  "pages": 2,
  "current_page": 1,
  "query": "python"
}
```

#### Get Job by ID
```http
GET /api/jobs/{id}
```

#### Get Statistics
```http
GET /api/stats
```

**Response:**
```json
{
  "total_jobs": 150,
  "total_companies": 45,
  "remote_jobs": 75,
  "remote_percentage": 50.0,
  "by_source": {
    "python-demo": 50,
    "nodejs-demo": 100
  },
  "recent_scrapes": [...]
}
```

#### Get Scraper Logs
```http
GET /api/logs?page=1&per_page=50
```

#### Trigger Scraping (Demo)
```http
POST /api/scrape
Content-Type: application/json

{
  "source": "all"
}
```

## 🗂️ Project Structure

```
job-scraper/
├── app.py                  # Flask application
├── scraper_python.py       # Python scraper with BeautifulSoup
├── scraper_nodejs.js       # Node.js scraper with Puppeteer
├── requirements.txt        # Python dependencies
├── package.json            # Node.js dependencies
├── Dockerfile             # Docker configuration
├── docker-compose.yml     # Docker Compose setup
├── .env.example           # Environment variables template
├── .gitignore             # Git ignore file
├── static/                # Frontend files
│   ├── index.html        # Dashboard HTML
│   ├── style.css         # Styles
│   └── app.js            # Frontend JavaScript
└── README.md             # This file
```

## 🎯 Use Cases

This project demonstrates:

1. **Full-Stack Development**: Python backend + JavaScript frontend
2. **API Design**: RESTful API with proper endpoints and responses
3. **Database Management**: SQLAlchemy ORM, models, migrations
4. **Web Scraping**: Both static (BeautifulSoup) and dynamic (Puppeteer)
5. **Containerization**: Docker and Docker Compose
6. **Modern Frontend**: Responsive UI with vanilla JavaScript
7. **Best Practices**: Error handling, logging, environment config
8. **Production Ready**: Gunicorn, health checks, proper structure

## 🧪 Testing

### Manual Testing

```bash
# Test API endpoints
curl http://localhost:5000/api/stats
curl http://localhost:5000/api/jobs?page=1
curl http://localhost:5000/api/jobs/search?q=python

# Test scrapers
python scraper_python.py
node scraper_nodejs.js
```

### Unit Tests (Coming Soon)

```bash
# Python tests
pytest

# Node.js tests
npm test
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file based on `.env.example`:

```env
FLASK_APP=app.py
FLASK_ENV=development
DATABASE_URL=sqlite:///jobs.db
API_PORT=5000
```

## 🚢 Deployment

### Docker Deployment

```bash
# Build image
docker build -t job-scraper .

# Run container
docker run -p 5000:5000 job-scraper
```

### Production Considerations

1. **Database**: Migrate to PostgreSQL for production
   ```python
   DATABASE_URL=postgresql://user:pass@localhost/jobsdb
   ```

2. **Environment**: Set `FLASK_ENV=production`

3. **Secret Key**: Generate secure secret key
   ```python
   SECRET_KEY=$(python -c 'import secrets; print(secrets.token_hex())')
   ```

4. **HTTPS**: Use reverse proxy (Nginx) with SSL certificate

5. **Monitoring**: Add logging, error tracking (Sentry)

6. **Rate Limiting**: Implement rate limiting for API

## 📝 Development Notes

### Adding New Scrapers

1. Create a new scraper file (e.g., `scraper_linkedin.py`)
2. Implement the scraping logic
3. Save jobs using the Job model
4. Create scraper logs for tracking

### Customizing Scraping

Edit selectors in scrapers to match target websites:

```javascript
// Node.js scraper
const selectors = {
    jobCard: '.job-listing',
    title: '.job-title',
    company: '.company-name',
    location: '.location',
    link: 'a.job-link'
};
```

```python
# Python scraper
job_cards = soup.find_all('div', class_='job-listing')
```

## 🤝 Contributing

This is a portfolio project, but suggestions are welcome!

## 📄 License

MIT License - Feel free to use this project for learning and portfolio purposes.

## 👨‍💻 Author

Built to demonstrate full-stack development skills with Python, Node.js, and modern web technologies.

## 🎓 Skills Demonstrated

- ✅ Python (Flask, SQLAlchemy, BeautifulSoup)
- ✅ JavaScript (Node.js, Puppeteer, Async/Await)
- ✅ RESTful API Design
- ✅ Database Design & ORM
- ✅ Web Scraping (Static & Dynamic)
- ✅ Frontend Development (HTML/CSS/JS)
- ✅ Docker & Containerization
- ✅ Git & Version Control
- ✅ Project Structure & Organization
- ✅ Documentation

---

**Note**: This is a demonstration project. In production, always respect websites' `robots.txt` and terms of service when scraping. Consider using official APIs when available.
