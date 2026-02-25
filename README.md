# Banglar Yuva Sathi API

FastAPI-based backend application for Banglar Yuva Sathi scheme management.

## Features

- User authentication and authorization
- Email verification
- Form submission and management
- File upload capabilities
- Database migrations with Alembic
- Production-ready Docker deployment

## Technology Stack

- **Backend**: FastAPI, Python 3.14
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy
- **Migrations**: Alembic
- **Authentication**: JWT tokens
- **Email**: FastAPI Mail
- **Containerization**: Docker

## Development Setup

### Prerequisites

- Python 3.14+
- PostgreSQL database
- Git

### Local Development

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd banglar-yuva-sathi
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Linux/Mac
   # or
   .venv\Scripts\activate  # Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Run database migrations**
   ```bash
   alembic upgrade head
   ```

6. **Seed the database** (optional)
   ```bash
   python scripts/seed.py
   ```

7. **Start the development server**
   ```bash
   fastapi dev app/main.py
   ```

   The API will be available at `http://localhost:8000`
   Documentation at `http://localhost:8000/docs`

## Docker Deployment

### Production Deployment

1. **Build the Docker image**
   ```bash
   docker build -t banglar-yuva-sathi .
   ```

2. **Run the container**
   ```bash
   docker run -d \
     --name banglar-yuva-sathi-api \
     -p 8000:8000 \
     --env-file .env \
     -v $(pwd)/private_uploads:/app/private_uploads \
     banglar-yuva-sathi
   ```

### Using Docker Compose (Recommended)

1. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

2. **Start all services**
   ```bash
   docker-compose up -d
   ```

3. **View logs**
   ```bash
   docker-compose logs -f app
   ```

4. **Stop services**
   ```bash
   docker-compose down
   ```

### Docker Compose Services

- **app**: FastAPI application (port 8000)
- **db**: PostgreSQL database (port 5432) - optional
- **redis**: Redis cache (port 6379) - optional

## Environment Variables

### Required
- `DATABASE_URL`: PostgreSQL connection string
- `SECRET_KEY`: JWT secret key (32+ chars)
- `FERNET_KEY`: Encryption key (44 chars)

### Optional
- `ENV`: Environment (development/production)
- `ACCESS_TOKEN_EXPIRE`: Token expiry in minutes (default: 60)
- `EMAIL_VERIFICATION_EXPIRE`: Email token expiry (default: 30)
- `FILE_MAX_SIZE_MB`: Max file size (default: 5)
- `FILE_STORAGE_PATH`: Upload directory (default: private_uploads)
- `FILE_ALLOWED_EXTENSIONS`: Allowed file extensions
- `SMTP_HOST`: SMTP server
- `SMTP_PORT`: SMTP port
- `SMTP_FROM`: From email address
- `SMTP_USERNAME`: SMTP username
- `SMTP_PASSWORD`: SMTP password
- `CORS_ORIGINS`: Allowed CORS origins

## API Documentation

Once running, visit:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## Database Migrations

### Create new migration
```bash
alembic revision --autogenerate -m "description"
```

### Apply migrations
```bash
alembic upgrade head
```

### Check migration status
```bash
alembic current
alembic history
```

## Project Structure

```
├── app/
│   ├── api/          # API routes
│   ├── core/         # Core functionality (config, security)
│   ├── db/           # Database models and CRUD
│   ├── services/      # Business logic
│   └── main.py       # FastAPI application
├── migrations/        # Alembic migrations
├── scripts/          # Utility scripts
├── private_uploads/  # File uploads
├── Dockerfile        # Docker configuration
├── docker-compose.yml # Docker Compose setup
├── requirements.txt   # Python dependencies
└── .env            # Environment variables
```

## Health Checks

The application includes health checks:
- **Docker**: Built-in health check endpoint
- **Manual**: `GET /` returns application status

## Security Considerations

- Environment variables are never committed to version control
- Non-root user used in Docker containers
- JWT tokens for authentication
- Password hashing with bcrypt
- File upload restrictions

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

[Add your license information here]

## Support

For issues and questions, please create an issue in the repository.