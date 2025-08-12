# Organizations Directory API

A comprehensive REST API application for managing a directory of Organizations, Buildings, and Activities with geographic search capabilities and hierarchical activity classification.

## 📋 Project Description

This FastAPI application provides a powerful API for managing organizational directories with the following core entities:

- **Organizations**: Company/organization cards with names, multiple phone numbers, building locations, and activity classifications
- **Buildings**: Physical locations with detailed addresses and precise geographic coordinates (latitude/longitude)
- **Activities**: Hierarchical classification system for organization types with up to 3 levels of nesting (e.g., Food > Meat Products > Beef Products)

### Key Features

- 🔐 **API Key Authentication**: Secure access control
- 🌍 **Geographic Search**: Find organizations within specified radius or rectangular areas
- 🌳 **Hierarchical Activity Search**: Search with automatic tree traversal for nested activities
- 🔍 **Advanced Search**: Organization search by name, location, and activity type with partial matching
- 📚 **Automatic Documentation**: Interactive Swagger UI and ReDoc interfaces
- 🐳 **Docker Ready**: Complete containerization for easy deployment
- 🧪 **Comprehensive Testing**: Full test suite with pytest
- 📊 **Test Data**: Pre-populated realistic test data for development and testing

## 🛠 Tech Stack

- **FastAPI**: Modern, fast web framework for building APIs with Python 3.7+
- **Pydantic**: Data validation and settings management using Python type annotations
- **SQLAlchemy**: SQL toolkit and Object-Relational Mapping (ORM)
- **Alembic**: Lightweight database migration tool for SQLAlchemy
- **PostgreSQL**: Primary database with geographic search capabilities
- **Docker & Docker Compose**: Containerization for easy deployment
- **pytest**: Testing framework

## 🚀 Quick Start

### Option 1: Using Docker (Recommended)

This is the fastest way to get the application running:

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd test-api

# 2. Copy and configure environment variables
cp .env.example .env
# Edit .env if needed (default values work for Docker setup)

# 3. Start the application with Docker Compose
docker-compose up --build

# 4. The API will be available at:
# - API: http://localhost:8000
# - Swagger UI: http://localhost:8000/docs
# - ReDoc: http://localhost:8000/redoc
```

The Docker setup automatically:
- Starts PostgreSQL database
- Runs database migrations
- Populates test data
- Starts the FastAPI server

### Option 2: Local Development with Conda

For development with the conda environment:

```bash
# 1. Create and activate conda environment
conda create -n orgs python=3.11
conda activate orgs

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up PostgreSQL database
# Install PostgreSQL locally and create database:
createdb organizations_db

# 4. Configure environment variables
cp .env.example .env
# Edit .env with your local database credentials:
# DATABASE_URL=postgresql://username:password@localhost:5432/organizations_db
# API_KEY=your-secret-api-key-here

# 5. Run database migrations
alembic upgrade head

# 6. Populate test data
python scripts/populate_data.py

# 7. Start the development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 🔑 Authentication

The API uses API key authentication. Include the API key in the `X-API-Key` header:

```bash
curl -H "X-API-Key: your-secret-api-key-here" \
     http://localhost:8000/organizations/
```

**Default API Key for Development**: `development-api-key`

**⚠️ Important**: Change the API key in production by setting the `API_KEY` environment variable.

## 📚 API Usage Examples

### 1. List All Organizations

```bash
curl -H "X-API-Key: development-api-key" \
     "http://localhost:8000/organizations/?page=1&size=10"
```

### 2. Get Organization by ID

```bash
curl -H "X-API-Key: development-api-key" \
     "http://localhost:8000/organizations/1"
```

### 3. Search Organizations by Name

```bash
curl -H "X-API-Key: development-api-key" \
     "http://localhost:8000/organizations/search/by-name/?query=Рога"
```

### 4. Find Organizations in a Building

```bash
curl -H "X-API-Key: development-api-key" \
     "http://localhost:8000/buildings/1/organizations/"
```

### 5. Search by Activity (with hierarchical search)

```bash
# Find all organizations in "Food" category (includes subcategories)
curl -H "X-API-Key: development-api-key" \
     "http://localhost:8000/organizations/search/by-activity/?activity_id=1"
```

### 6. Geographic Search by Radius

```bash
# Find organizations within 5km of Moscow center
curl -H "X-API-Key: development-api-key" \
     "http://localhost:8000/organizations/search/by-location/?lat=55.7558&lon=37.6176&radius_km=5"
```

### 7. Geographic Search by Rectangular Area

```bash
# Find organizations in a rectangular area
curl -H "X-API-Key: development-api-key" \
     "http://localhost:8000/organizations/search/by-location/?min_lat=55.7&max_lat=55.8&min_lon=37.5&max_lon=37.7"
```

### 8. List Buildings

```bash
curl -H "X-API-Key: development-api-key" \
     "http://localhost:8000/buildings/"
```

### 9. List Activities (Tree Structure)

```bash
curl -H "X-API-Key: development-api-key" \
     "http://localhost:8000/activities/"
```

## 🔧 Environment Variables

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `APP_NAME` | Application name | "Organizations Directory API" | No |
| `DEBUG` | Enable debug mode | `false` | No |
| `API_KEY` | API authentication key | - | **Yes** |
| `DATABASE_URL` | PostgreSQL connection string | - | **Yes** |
| `HOST` | Server host | "0.0.0.0" | No |
| `PORT` | Server port | 8000 | No |
| `MAX_SEARCH_RADIUS_KM` | Maximum search radius in km | 100.0 | No |
| `DEFAULT_PAGE_SIZE` | Default pagination size | 20 | No |
| `MAX_PAGE_SIZE` | Maximum pagination size | 100 | No |
| `MAX_ACTIVITY_DEPTH` | Maximum activity nesting levels | 3 | No |

### Example .env file:

```env
# Application settings
APP_NAME=Organizations Directory API
DEBUG=false
API_KEY=your-secret-api-key-here

# Database settings
DATABASE_URL=postgresql://user:password@localhost:5432/organizations_db

# Server settings
HOST=0.0.0.0
PORT=8000
```

## 🧪 Testing

### Run All Tests

```bash
# With conda environment activated
conda activate orgs
python -m pytest tests/ -v
```

### Run Specific Test Categories

```bash
# Test API endpoints
python -m pytest tests/test_api.py -v

# Test database operations
python -m pytest tests/test_crud.py -v

# Test authentication
python -m pytest tests/test_auth.py -v

# Test with coverage
python -m pytest tests/ --cov=app --cov-report=html
```

## 📖 API Documentation

Once the server is running, you can access interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
  - Interactive API explorer with request/response examples
  - Try out endpoints directly from the browser
  
- **ReDoc**: http://localhost:8000/redoc
  - Clean, responsive API documentation
  - Better for reading and understanding API structure

## 🏗 Project Structure

```
test-api/
├── app/                        # Main application code
│   ├── __init__.py
│   ├── main.py                # FastAPI application entry point
│   ├── api/                   # API routes and endpoints
│   │   ├── __init__.py
│   │   ├── api.py            # Main API router
│   │   └── endpoints/        # Individual endpoint modules
│   │       ├── __init__.py
│   │       ├── buildings.py  # Building-related endpoints
│   │       ├── activities.py # Activity-related endpoints
│   │       └── organizations.py # Organization-related endpoints
│   ├── core/                 # Core functionality
│   │   ├── __init__.py
│   │   ├── config.py        # Application configuration
│   │   └── security.py      # Authentication and security
│   ├── crud/                 # Database operations
│   │   ├── __init__.py
│   │   ├── building.py      # Building CRUD operations
│   │   ├── activity.py      # Activity CRUD operations
│   │   └── organization.py  # Organization CRUD operations
│   ├── db/                   # Database configuration
│   │   ├── __init__.py
│   │   ├── base.py          # Base model imports
│   │   └── database.py      # Database connection setup
│   ├── models/               # SQLAlchemy models
│   │   ├── __init__.py
│   │   ├── building.py      # Building model
│   │   ├── activity.py      # Activity model (tree structure)
│   │   └── organization.py  # Organization and related models
│   └── schemas/              # Pydantic schemas for API
│       ├── __init__.py
│       ├── building.py      # Building schemas
│       ├── activity.py      # Activity schemas
│       ├── organization.py  # Organization schemas
│       └── common.py        # Common schemas and utilities
├── alembic/                  # Database migrations
├── scripts/                  # Utility scripts
│   └── populate_data.py     # Test data population script
├── tests/                    # Test suite
├── docker-compose.yml       # Docker Compose configuration
├── Dockerfile               # Docker image configuration
├── requirements.txt         # Python dependencies
├── alembic.ini             # Alembic configuration
├── .env.example            # Environment variables template
└── README.md               # This file
```

## 🔍 Key API Features

### Geographic Search
- **Radius Search**: Find organizations within a specified distance from a point
- **Rectangular Search**: Find organizations within a bounding box
- **Precise Coordinates**: Uses latitude/longitude for accurate location matching

### Hierarchical Activity Search
- **Tree Traversal**: Searching for a parent activity automatically includes all child activities
- **Flexible Nesting**: Support for up to 3 levels of activity categories
- **Example**: Searching for "Food" returns organizations with "Food", "Meat Products", "Dairy Products", etc.

### Advanced Organization Search
- **Name Search**: Partial matching with case-insensitive search
- **Multi-criteria**: Combine location, activity, and name filters
- **Pagination**: Efficient handling of large result sets

## 🚀 Deployment

For detailed deployment instructions, see [DEPLOYMENT.md](DEPLOYMENT.md).

Quick deployment options:
- **Docker Compose**: Recommended for most use cases
- **Kubernetes**: For production clusters
- **Traditional Server**: Direct installation on Linux servers

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests (`python -m pytest tests/ -v`)
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## ⚡ Performance Notes

- Database indexes on geographic coordinates for fast location searches
- Optimized tree traversal queries for activity hierarchies
- Connection pooling for database efficiency
- Pagination to handle large datasets efficiently

## 🐛 Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Check DATABASE_URL format
   - Ensure PostgreSQL is running
   - Verify database exists

2. **Authentication Failed**
   - Verify X-API-Key header is included
   - Check API_KEY environment variable
   - Ensure key is at least 8 characters

3. **Docker Issues**
   - Run `docker-compose down -v` to reset containers
   - Check port 8000 and 5433 are available
   - Verify Docker and Docker Compose are installed

For more detailed troubleshooting, see [DEPLOYMENT.md](DEPLOYMENT.md).
