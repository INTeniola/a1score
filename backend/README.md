# A1Score Backend API

A FastAPI-based backend for the A1Score AI study tool application.

## Features

- **User Authentication**: JWT-based authentication with registration and login
- **Document Management**: Upload and manage study documents
- **Study Sessions**: Track study sessions with topics and duration
- **Quiz System**: Create and take quizzes based on documents
- **Progress Tracking**: Monitor user progress across different topics
- **Database Migrations**: Alembic for database schema management

## Database Schema

The application uses PostgreSQL with the following main entities:

- **Users**: User accounts with authentication and preferences
- **Documents**: Study documents uploaded by users
- **Study Sessions**: Tracked study sessions with topics and duration
- **Quizzes**: Quiz questions generated from documents
- **Quiz Attempts**: User quiz attempts and scores
- **User Progress**: Progress tracking across topics

See [DATABASE_SCHEMA.md](./DATABASE_SCHEMA.md) for detailed schema information.

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd a1score/backend
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   Create a `.env` file in the backend directory:
   ```env
   DATABASE_URL=postgresql://user:password@localhost/a1score
   SECRET_KEY=your-secret-key-change-this-in-production
   ALLOWED_HOSTS=["http://localhost:3000", "http://127.0.0.1:3000"]
   ```

5. **Set up the database**
   ```bash
   # Make sure PostgreSQL is running
   python setup_database.py
   ```

6. **Run database migrations**
   ```bash
   alembic upgrade head
   ```

## Running the Application

```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

## API Documentation

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register a new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user info
- `GET /api/auth/verify-token` - Verify JWT token

### Documents
- `POST /api/documents/` - Create a new document
- `GET /api/documents/` - Get user's documents
- `GET /api/documents/{id}` - Get specific document
- `PUT /api/documents/{id}` - Update document
- `DELETE /api/documents/{id}` - Delete document

### Study Sessions
- `POST /api/study-sessions/` - Create a study session
- `GET /api/study-sessions/` - Get user's study sessions
- `GET /api/study-sessions/{id}` - Get specific session
- `PUT /api/study-sessions/{id}` - Update session
- `DELETE /api/study-sessions/{id}` - Delete session
- `GET /api/study-sessions/stats/summary` - Get study statistics

## Database Migrations

### Creating a new migration
```bash
alembic revision --autogenerate -m "Description of changes"
```

### Applying migrations
```bash
alembic upgrade head
```

### Rolling back migrations
```bash
alembic downgrade -1
```

## Project Structure

```
backend/
├── app/
│   ├── api/                 # API route handlers
│   │   ├── auth.py         # Authentication endpoints
│   │   ├── documents.py    # Document management
│   │   └── study_sessions.py # Study session tracking
│   ├── core/               # Core configuration
│   │   ├── config.py       # Application settings
│   │   └── database.py     # Database configuration
│   ├── models/             # SQLAlchemy models
│   │   ├── user.py         # User model
│   │   ├── document.py     # Document model
│   │   ├── study_session.py # Study session model
│   │   ├── quiz.py         # Quiz model
│   │   ├── quiz_attempt.py # Quiz attempt model
│   │   └── user_progress.py # User progress model
│   ├── services/           # Business logic
│   │   └── auth.py         # Authentication services
│   └── utils/              # Utility functions
│       └── dependencies.py # FastAPI dependencies
├── alembic/                # Database migrations
├── main.py                 # FastAPI application
├── requirements.txt        # Python dependencies
├── alembic.ini            # Alembic configuration
├── setup_database.py      # Database setup script
└── README.md              # This file
```

## Development

### Adding New Models

1. Create the model in `app/models/`
2. Import it in `app/models/__init__.py`
3. Import it in `alembic/env.py`
4. Create a migration: `alembic revision --autogenerate -m "Add new model"`
5. Apply the migration: `alembic upgrade head`

### Adding New API Endpoints

1. Create the router in `app/api/`
2. Import and include the router in `main.py`
3. Add appropriate authentication dependencies
4. Update this README with endpoint documentation

## Testing

```bash
# Run tests (when implemented)
pytest

# Run with coverage
pytest --cov=app
```

## Deployment

1. Set production environment variables
2. Use a production ASGI server like Gunicorn with Uvicorn workers
3. Set up a reverse proxy (nginx)
4. Configure SSL/TLS
5. Set up database backups

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

[Add your license information here]
