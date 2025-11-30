"""
Job Scraper API - Flask Application
Professional job scraper with Flask backend and Node.js scrapers
"""
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder='static')
CORS(app)

# Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///jobs.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JSON_SORT_KEYS'] = False

db = SQLAlchemy(app)
migrate = Migrate(app, db)

# Models
class Job(db.Model):
    """Job posting model"""
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    company = db.Column(db.String(200), nullable=False)
    location = db.Column(db.String(200))
    salary = db.Column(db.String(100))
    description = db.Column(db.Text)
    url = db.Column(db.String(500), unique=True)
    source = db.Column(db.String(50))  # indeed, linkedin, etc.
    posted_date = db.Column(db.DateTime)
    scraped_at = db.Column(db.DateTime, default=datetime.utcnow)
    technologies = db.Column(db.String(500))  # comma-separated
    remote = db.Column(db.Boolean, default=False)

    def to_dict(self):
        """Convert job to dictionary"""
        return {
            'id': self.id,
            'title': self.title,
            'company': self.company,
            'location': self.location,
            'salary': self.salary,
            'description': self.description,
            'url': self.url,
            'source': self.source,
            'posted_date': self.posted_date.isoformat() if self.posted_date else None,
            'scraped_at': self.scraped_at.isoformat(),
            'technologies': self.technologies.split(',') if self.technologies else [],
            'remote': self.remote
        }

class ScraperLog(db.Model):
    """Scraping activity log"""
    id = db.Column(db.Integer, primary_key=True)
    source = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(20))  # success, error, running
    jobs_found = db.Column(db.Integer, default=0)
    jobs_saved = db.Column(db.Integer, default=0)
    error_message = db.Column(db.Text)
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)

    def to_dict(self):
        return {
            'id': self.id,
            'source': self.source,
            'status': self.status,
            'jobs_found': self.jobs_found,
            'jobs_saved': self.jobs_saved,
            'error_message': self.error_message,
            'started_at': self.started_at.isoformat(),
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }

# Routes
@app.route('/')
def index():
    """Serve frontend dashboard"""
    return send_from_directory('static', 'index.html')

@app.route('/api')
def api_info():
    """API information endpoint"""
    return jsonify({
        'name': 'Job Scraper API',
        'version': '1.0.0',
        'description': 'Professional job scraper with Flask and Node.js',
        'endpoints': {
            'jobs': '/api/jobs',
            'job_detail': '/api/jobs/<id>',
            'search': '/api/jobs/search?q=<query>',
            'scraper_logs': '/api/logs',
            'scrape_trigger': '/api/scrape',
            'stats': '/api/stats'
        }
    })

@app.route('/api/jobs', methods=['GET'])
def get_jobs():
    """Get all jobs with pagination and filtering"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    source = request.args.get('source')
    remote = request.args.get('remote')

    query = Job.query

    if source:
        query = query.filter_by(source=source)
    if remote is not None:
        query = query.filter_by(remote=remote.lower() == 'true')

    query = query.order_by(Job.scraped_at.desc())

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'jobs': [job.to_dict() for job in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'per_page': per_page
    })

@app.route('/api/jobs/<int:job_id>', methods=['GET'])
def get_job(job_id):
    """Get specific job by ID"""
    job = Job.query.get_or_404(job_id)
    return jsonify(job.to_dict())

@app.route('/api/jobs/search', methods=['GET'])
def search_jobs():
    """Search jobs by keyword"""
    query = request.args.get('q', '')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)

    if not query:
        return jsonify({'error': 'Query parameter q is required'}), 400

    search = f"%{query}%"
    jobs_query = Job.query.filter(
        db.or_(
            Job.title.ilike(search),
            Job.company.ilike(search),
            Job.description.ilike(search),
            Job.technologies.ilike(search)
        )
    ).order_by(Job.scraped_at.desc())

    pagination = jobs_query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'jobs': [job.to_dict() for job in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'query': query
    })

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get scraper statistics"""
    total_jobs = Job.query.count()
    total_companies = db.session.query(Job.company).distinct().count()
    remote_jobs = Job.query.filter_by(remote=True).count()

    sources = db.session.query(
        Job.source,
        db.func.count(Job.id)
    ).group_by(Job.source).all()

    recent_logs = ScraperLog.query.order_by(
        ScraperLog.started_at.desc()
    ).limit(10).all()

    return jsonify({
        'total_jobs': total_jobs,
        'total_companies': total_companies,
        'remote_jobs': remote_jobs,
        'remote_percentage': round((remote_jobs / total_jobs * 100) if total_jobs > 0 else 0, 2),
        'by_source': {source: count for source, count in sources},
        'recent_scrapes': [log.to_dict() for log in recent_logs]
    })

@app.route('/api/logs', methods=['GET'])
def get_logs():
    """Get scraper logs"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 50, type=int)

    pagination = ScraperLog.query.order_by(
        ScraperLog.started_at.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'logs': [log.to_dict() for log in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })

@app.route('/api/scrape', methods=['POST'])
def trigger_scrape():
    """Trigger scraping job (calls Node.js scraper)"""
    data = request.get_json() or {}
    source = data.get('source', 'all')

    # Create log entry
    log = ScraperLog(source=source, status='queued')
    db.session.add(log)
    db.session.commit()

    return jsonify({
        'message': 'Scraping job queued',
        'log_id': log.id,
        'source': source,
        'note': 'Implement actual scraper trigger in production'
    }), 202

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)
