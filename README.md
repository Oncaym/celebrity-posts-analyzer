# Celebrity Posts Collector & Analysis Tool

A hackathon project that collects and analyzes celebrity social media posts using Replicate AI and DigitalOcean infrastructure.

## Features

- 📊 Collect posts from multiple social media platforms
- 🤖 AI-powered statement analysis using Replicate
- 📈 Track recurring themes and statements over time
- 🗓️ Correlate posts with major events and news
- 📉 Sentiment analysis and engagement metrics
- 🎨 Interactive dashboard with visualizations

## Tech Stack

### Infrastructure
- **DigitalOcean App Platform**: Web application hosting
- **DigitalOcean Managed PostgreSQL**: Database
- **DigitalOcean Spaces**: Object storage for cached data
- **DigitalOcean Functions**: Serverless scraping tasks

### AI/ML
- **Replicate API**: LLM analysis (Llama 2, Mistral)
- **NLP Models**: Statement extraction, sentiment analysis

### Backend
- **FastAPI**: Python web framework
- **SQLAlchemy**: ORM
- **Celery**: Background task processing
- **Redis**: Caching and task queue

### Frontend
- **React**: UI framework
- **Chart.js/Recharts**: Data visualization
- **Tailwind CSS**: Styling

## Project Structure

```
celebrity-posts-analyzer/
├── backend/
│   ├── app/
│   │   ├── api/           # API endpoints
│   │   ├── models/        # Database models
│   │   ├── services/      # Business logic
│   │   └── utils/         # Helper functions
│   ├── requirements.txt
│   └── main.py
├── frontend/
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── pages/         # Page components
│   │   ├── services/      # API services
│   │   └── utils/         # Utilities
│   ├── package.json
│   └── public/
├── config/
│   ├── .env.example
│   └── digitalocean.yaml
├── scripts/
│   └── deploy.sh
└── tests/
```

## Setup

### Prerequisites
- Python 3.9+
- Node.js 16+
- PostgreSQL (or DigitalOcean Managed Database)
- Redis
- Replicate API key
- Social media API keys

### Environment Variables

Copy `.env.example` to `.env` and fill in:

```bash
# Database
DATABASE_URL=postgresql://user:pass@localhost/celebrity_analyzer

# Replicate
REPLICATE_API_TOKEN=your_replicate_token

# Social Media APIs
TWITTER_API_KEY=your_twitter_key
TWITTER_API_SECRET=your_twitter_secret
# Add other platform credentials

# DigitalOcean
DO_SPACES_KEY=your_spaces_key
DO_SPACES_SECRET=your_spaces_secret
DO_SPACES_REGION=nyc3
DO_SPACES_BUCKET=celebrity-posts

# Redis
REDIS_URL=redis://localhost:6379
```

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

## Deployment to DigitalOcean

1. **Database**: Create a Managed PostgreSQL cluster
2. **Spaces**: Create a Space for object storage
3. **App Platform**: Deploy both backend and frontend
4. **Environment Variables**: Set in App Platform settings

See `config/digitalocean.yaml` for deployment configuration.

## API Endpoints

- `POST /api/celebrities`: Add celebrity to track
- `GET /api/celebrities/{id}/posts`: Get collected posts
- `POST /api/analyze`: Trigger analysis job
- `GET /api/analysis/{id}`: Get analysis results
- `GET /api/timeline/{id}`: Get event timeline

## Usage

1. Add celebrities to track via the dashboard
2. System automatically collects posts periodically
3. AI analyzes posts for recurring statements and themes
4. View results in the interactive dashboard
5. Explore correlations with major events

## License

MIT
