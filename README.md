# Organizations directory API

A read-only REST API for a directory of organizations, the buildings they are in and what they do. FastAPI, SQLAlchemy and PostgreSQL, with Alembic migrations, API-key authentication and 119 tests.

It answers three kinds of question:

- **By name:** part of a name is enough.
- **By place:** every organization within a radius of a point, or inside a rectangle.
- **By activity:** activities form a tree of up to three levels, and a search includes everything below. "Food" also finds "Meat products".

## Run it

You need Docker. This starts PostgreSQL, runs the migrations, loads sample data and starts the API:

```bash
git clone https://github.com/ali-salloum6/orgs-directory.git
cd orgs-directory
docker compose up --build
```

The interactive documentation is at http://localhost:8000/docs. The sample key is `development-api-key`.

## Try it

```bash
# All organizations, a page at a time
curl -H "X-API-Key: development-api-key" "http://localhost:8000/api/v1/organizations/?page=1&size=10"

# One organization
curl -H "X-API-Key: development-api-key" "http://localhost:8000/api/v1/organizations/1"

# By part of the name
curl -H "X-API-Key: development-api-key" -G "http://localhost:8000/api/v1/organizations/search/by-name/" --data-urlencode "query=food"

# Within 5 km of a point
curl -H "X-API-Key: development-api-key" "http://localhost:8000/api/v1/organizations/search/by-location/?latitude=55.7558&longitude=37.6176&radius_km=5"

# Inside a rectangle
curl -H "X-API-Key: development-api-key" "http://localhost:8000/api/v1/organizations/search/by-location/?south_lat=55.7&north_lat=55.8&west_lon=37.5&east_lon=37.7"

# By activity, with everything below it
curl -H "X-API-Key: development-api-key" "http://localhost:8000/api/v1/organizations/search/by-activity/?activity_id=1"

# The buildings, the organizations in one, and the activity tree
curl -H "X-API-Key: development-api-key" "http://localhost:8000/api/v1/buildings/"
curl -H "X-API-Key: development-api-key" "http://localhost:8000/api/v1/buildings/1/organizations/"
curl -H "X-API-Key: development-api-key" "http://localhost:8000/api/v1/activities/"
```

## Tests

They run on an in-memory SQLite database, so they need no PostgreSQL:

```bash
pip install -r requirements.txt
API_KEY=development-api-key DATABASE_URL=sqlite:// python -m pytest
```

## Where things are

- `app/api`: the routes
- `app/crud`: the queries, including the geographic and tree searches
- `app/models` and `app/schemas`: the tables, and what the API returns
- `alembic`: the migrations
- `scripts/populate_data.py`: the sample data
