# Science Bowl Quiz Application

A full-stack quiz application for Science Bowl questions with React frontend and FastAPI backend, featuring user authentication, session management, and analytics.

## Features

- 📚 Multiple quiz sets from JSON files
- 🔐 User authentication with login/register
- 🎯 Interactive question interface with multiple choice options
- 🔊 Text-to-speech read aloud functionality
- 🔴 Buzzer button with beep sound
- 📊 Real-time scoring and analytics with charts
- 📈 Performance tracking and statistics
- 💾 MongoDB database for persistent storage
- 📋 Session management (start/end quiz sessions)
- 📉 Comprehensive analytics dashboard

## Quick Start with Docker (Recommended)

The easiest way to run the application is using Docker. This method automatically sets up MongoDB, the backend API, and the frontend.

### Prerequisites

- **Docker** (version 20.10 or later)
- **Docker Compose** (version 2.0 or later)

Check if Docker is installed:
```bash
docker --version
docker-compose --version
```

### Quick Start

1. **Start all services (default ports):**
   ```bash
   ./docker-start.sh
   ```
   
   This script will:
   - Build Docker images for all services
   - Start MongoDB, backend, and frontend containers
   - Wait for services to be ready
   - Display the application URLs

2. **Start with custom ports:**
   ```bash
   # Custom frontend and backend ports
   ./docker-start.sh -f 3000 -b 8080
   
   # Only change frontend port
   ./docker-start.sh --frontend-port 8080
   
   # Only change backend port
   ./docker-start.sh --backend-port 9000
   
   # Show help
   ./docker-start.sh --help
   ```

3. **Access the application:**
   - **Frontend**: http://localhost (or http://localhost:PORT if custom port)
   - **Backend API Docs**: http://localhost:8000/docs (or custom port)
   - **Backend API**: http://localhost:8000/api (or custom port)

4. **First-time setup:**
   - Open the frontend URL in your browser
   - Register a new account or login
   - Select a quiz set and start a session

### Docker Services

The application runs in three containers:

- **MongoDB** (port 27017) - Database server with persistent storage
- **Backend** (port 8000) - FastAPI application with automatic database initialization
- **Frontend** (port 80) - React application served via Nginx

### Common Docker Commands

**View logs:**
```bash
docker-compose logs -f
```

**View logs for a specific service:**
```bash
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f mongodb
```

**Stop services:**
```bash
docker-compose down
```

**Stop and remove all data (fresh start):**
```bash
docker-compose down -v
```

**Restart services:**
```bash
docker-compose restart
```

**Rebuild after code changes:**
```bash
docker-compose build
docker-compose up -d
```

**Check service status:**
```bash
docker-compose ps
```

### Troubleshooting

**Ports already in use:**
- Use custom ports with the startup script:
  ```bash
  ./docker-start.sh -f 3000 -b 8080
  ```
- Or modify ports in `docker-compose.yml` directly
- Default ports: Frontend (80), Backend (8000), MongoDB (27017)

**Services won't start:**
```bash
# Check logs
docker-compose logs

# Rebuild from scratch
docker-compose build --no-cache
docker-compose up -d
```

**Database connection issues:**
```bash
# Check MongoDB is running
docker-compose ps mongodb

# View MongoDB logs
docker-compose logs mongodb

# Restart MongoDB
docker-compose restart mongodb
```

**Frontend can't connect to backend:**
```bash
# Verify backend is running
curl http://localhost:8000/docs

# Check backend logs
docker-compose logs backend
```

### Data Persistence

- **MongoDB data**: Stored in a Docker volume (`mongodb_data`) and persists between container restarts
- **Quiz data files**: Mounted from the `./data` directory, so changes to JSON files are immediately available
- **To reset everything**: Run `docker-compose down -v` (this removes all data)

### Environment Variables (Docker)

You can customize the Docker setup by modifying `docker-compose.yml` or setting environment variables:

- `DB_HOST`, `DB_PORT`, `DB_NAME` - MongoDB connection settings
- `CORS_ORIGINS` - Allowed CORS origins for the backend
- `VITE_API_BASE_URL` - Frontend API base URL (optional)

For more detailed Docker documentation, see [DOCKER.md](DOCKER.md).

For AWS deployment instructions, see [AWS_DEPLOYMENT.md](AWS_DEPLOYMENT.md).

## Manual Setup (Without Docker)

If you prefer to run the application without Docker, follow these steps:

### Prerequisites

- Python 3.10 or higher
- Node.js 18 or higher
- Poetry (for Python dependency management)
- MongoDB 4.4 or higher (running locally)

## Database Setup

1. **Install MongoDB** (if not already installed):
   ```bash
   # macOS
   brew tap mongodb/brew
   brew install mongodb-community
   brew services start mongodb-community
   
   # Linux
   sudo apt-get install mongodb
   sudo systemctl start mongod
   ```

2. **Set Environment Variables** (optional, defaults shown):
   ```bash
   export DB_HOST=localhost
   export DB_PORT=27017
   export DB_NAME=scibow
   export DB_USER=          # Optional, only if using authentication
   export DB_PASSWORD=      # Optional, only if using authentication
   export SECRET_KEY=your-secret-key-change-in-production
   ```

3. **Initialize Database Indexes**:
   ```bash
   cd backend
   poetry run python -m backend.init_db
   ```

   Or use the setup script:
   ```bash
   ./setup_db.sh
   ```

## Setup

### Backend Setup

1. Install dependencies:
```bash
cd backend
poetry install
```

2. Run the backend server:
```bash
poetry run uvicorn backend.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. Install dependencies:
```bash
cd frontend
npm install
```

2. Run the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:5173`

## Usage

### Getting Started

1. **Access the application:**
   - If using Docker: Open http://localhost
   - If running manually: Open http://localhost:5173

2. **Login/Register**: 
   - On first load, you'll see a login page
   - Register a new account or login with existing credentials

3. **Start Session**: 
   - Click "Start Science Bowl Quiz Session" to begin tracking your answers
   - This enables analytics and answer tracking

4. **Select Quiz Set**: 
   - Choose a quiz set from the dropdown (e.g., round1.json)
   - Questions will load automatically after starting a session

5. **Filter by Subject** (optional): 
   - Use the subject filter dropdown to focus on specific topics

### Taking the Quiz

6. **Answer Questions**: 
   - Voice automatically starts reading (Subject → Phase → Question → Options)
   - Press "BUZZER" to pause/resume voice reading
   - Click an option to answer (auto-submits for multiple choice)
   - For short answer questions, type your answer and click "Submit Answer"
   - Voice feedback will announce if your answer is correct or incorrect

7. **Navigation**: 
   - Use "Previous" and "Next" buttons to navigate between questions
   - View your current score in the scoring panel

8. **View Analytics**: 
   - Switch to "Analytics Dashboard" tab to see comprehensive statistics
   - View performance by subject, phase, and category
   - See detailed breakdowns and charts

9. **End Session**: 
   - Click "End Science Bowl Quiz Session" when done
   - View final statistics in the confirmation dialog

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login
- `GET /api/auth/me` - Get current user info

### Sessions
- `POST /api/sessions/start` - Start quiz session
- `POST /api/sessions/{session_id}/end` - End session
- `GET /api/sessions/active` - Get active session

### Answers
- `POST /api/answers` - Save answer (requires active session)

### Analytics
- `GET /api/analytics` - Get user analytics

### Quiz Sets
- `GET /api/quiz-sets` - Get list of available quiz sets
- `GET /api/quiz-sets/{filename}/questions` - Get all questions from a quiz set
- `GET /api/quiz-sets/{filename}/questions/{question_id}` - Get a specific question

## Database Schema

- **users**: User accounts with authentication
- **quiz_sessions**: Quiz session tracking
- **answers**: Individual answer records with metadata

## Analytics Features

The analytics dashboard provides:
- Overall statistics (sessions, questions, accuracy)
- Performance by subject
- Performance by phase (toss-up vs bonus)
- Performance by category (multiple choice vs short answer)
- Detailed breakdown tables

## PDF to JSON Parser

Use the utility script to parse PDF files:

```bash
python utils/pdf_to_json.py data/mit/round1.pdf
```

See `utils/README.md` for detailed instructions on using AWS Bedrock for PDF parsing.

## Project Structure

```
scibow/
├── backend/              # FastAPI backend
│   ├── main.py          # API endpoints
│   ├── database.py      # Database models
│   ├── auth.py          # Authentication
│   ├── session_manager.py # Session management
│   └── Dockerfile        # Backend container definition
├── frontend/             # React frontend
│   ├── src/
│   │   ├── components/
│   │   │   ├── Login.tsx
│   │   │   ├── SessionManager.tsx
│   │   │   ├── AnalyticsDashboard.tsx
│   │   │   └── ...
│   │   └── ...
│   ├── Dockerfile        # Frontend container definition
│   └── nginx.conf        # Nginx configuration
├── utils/                # Utility scripts
│   └── pdf_to_json.py
├── data/                 # Quiz data files
│   └── mit/
├── docker-compose.yml     # Docker orchestration
├── docker-start.sh        # Startup script
└── DOCKER.md             # Detailed Docker documentation
```
