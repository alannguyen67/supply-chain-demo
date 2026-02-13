[SETUP_GUIDE.md](https://github.com/user-attachments/files/25298381/SETUP_GUIDE.md)
# 🚀 Supply Chain + Open WebUI Setup Guide

## What This Sets Up

1. **PostgreSQL Database** - Stores your supply chain data (replaces Databricks for local testing)
2. **FastAPI Service** - Generates dummy data and provides query endpoints for agents
3. **Open WebUI** - Chat interface where you'll interact with your agent

## Prerequisites

Choose ONE of these:

### Option A: Docker (Easiest)
```bash
# Install Docker Desktop
# Mac: https://docs.docker.com/desktop/install/mac-install/
# Windows: https://docs.docker.com/desktop/install/windows-install/
# Linux: https://docs.docker.com/engine/install/
```

### Option B: Podman
```bash
# Install Podman
# Mac: brew install podman
# Linux: sudo apt install podman (or your package manager)
```

### Option C: Portainer
```bash
# Install Docker first, then:
docker volume create portainer_data
docker run -d -p 9000:9000 --name portainer --restart=always \
  -v /var/run/docker.sock:/var/run/docker.sock \
  -v portainer_data:/data portainer/portainer-ce
# Access at http://localhost:9000
```

---

## 📁 Project Structure

Create this folder structure:

```
supply-chain-demo/
├── docker-compose.yml          # Main orchestration file
├── Dockerfile.api              # API service container
├── requirements.txt            # Python dependencies
├── init_db.sql                 # Database schema
└── api/
    └── main.py                 # FastAPI application
```

---

## 🛠️ Setup Steps

### Step 1: Create Project Folder
```bash
mkdir supply-chain-demo
cd supply-chain-demo
```

### Step 2: Copy Files
Copy these 5 files into your folder:
1. `docker-compose.yml` (root)
2. `Dockerfile.api` (root)
3. `requirements.txt` (root)
4. `init_db.sql` (root)
5. `main.py` (in `api/` subfolder)

```bash
# Create api folder
mkdir api

# Then copy the files I provided
```

### Step 3: Start Everything

#### Using Docker Compose:
```bash
docker-compose up -d
```

#### Using Podman:
```bash
podman-compose up -d
# OR
podman play kube docker-compose.yml
```

#### Using Portainer:
1. Open Portainer at http://localhost:9000
2. Go to **Stacks** → **Add Stack**
3. Paste the `docker-compose.yml` content
4. Click **Deploy**

---

## ✅ Verify It's Working

### Step 1: Check Services Are Running
```bash
# Docker
docker ps

# Podman
podman ps

# You should see 3 containers:
# - supply_chain_db (PostgreSQL)
# - supply_chain_api (FastAPI)
# - open_webui (Open WebUI)
```

### Step 2: Test the API
```bash
# Check API health
curl http://localhost:8000/

# Should return:
# {"status":"healthy","service":"Supply Chain API","version":"1.0.0"}

# Get stats
curl http://localhost:8000/stats

# Should return:
# {"personnel_count":300,"recipe_count":5,"inventory_items":16,...}
```

### Step 3: Access Open WebUI
Open your browser to: **http://localhost:3000**

You should see the Open WebUI login page!

---

## 📊 What's Inside

### Database Tables (Auto-Generated on Startup)

1. **personnel** - 300 fake crew members
   ```sql
   SELECT * FROM personnel LIMIT 5;
   ```

2. **recipes** - 5 recipes with ingredients
   ```sql
   SELECT DISTINCT recipe_name FROM recipes;
   ```

3. **inventory** - 16 ingredients (50-day supply)
   ```sql
   SELECT ingredient_name, quantity, unit FROM inventory;
   ```

### API Endpoints (for Agent Later)

| Endpoint | Description | Example |
|----------|-------------|---------|
| `GET /` | Health check | `curl http://localhost:8000/` |
| `GET /personnel` | List crew | `curl http://localhost:8000/personnel?limit=10` |
| `GET /recipes` | List recipes | `curl http://localhost:8000/recipes` |
| `GET /inventory` | List inventory | `curl http://localhost:8000/inventory` |
| `GET /stats` | Database stats | `curl http://localhost:8000/stats` |
| `POST /query` | Custom SQL | See below |

### Example: Query Vegetarian Recipes
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "sql": "SELECT DISTINCT recipe_name FROM recipes WHERE recipe_name NOT IN (SELECT recipe_name FROM recipes WHERE ingredient_name LIKE '\''%Tuna%'\'')"
  }'
```

---

## 🔧 Configuration

### Change Database Password
In `docker-compose.yml`:
```yaml
environment:
  POSTGRES_PASSWORD: your_secure_password_here
```

Then update it in:
```yaml
environment:
  DATABASE_URL: postgresql://admin:your_secure_password_here@postgres:5432/supply_chain
```

### Use Different Ports
In `docker-compose.yml`:
```yaml
ports:
  - "5433:5432"   # Database (change first number)
  - "3001:8080"   # Open WebUI (change first number)
  - "8001:8000"   # API (change first number)
```

---

## 🎯 What's Next (After This Works)

Once you verify everything is running:

### Phase 2: Connect Agent to Data
1. Configure Open WebUI to connect to your API
2. Create a "tool" for the agent to query supply chain data
3. Test agent queries like:
   - "How many crew members do we have?"
   - "What recipes are vegetarian?"
   - "Do we have enough food for 60 days?"

### Phase 3: Advanced Features
1. Add more complex queries
2. Create forecasting tools
3. Build meal planning agent
4. Add dietary restriction filters

---

## 🐛 Troubleshooting

### Problem: Port already in use
```bash
# Find what's using the port
lsof -i :3000   # Mac/Linux
netstat -ano | findstr :3000   # Windows

# Change port in docker-compose.yml
```

### Problem: Database won't start
```bash
# Check logs
docker logs supply_chain_db

# Common fix: Remove old data
docker-compose down -v
docker-compose up -d
```

### Problem: API can't connect to database
```bash
# Check if database is healthy
docker inspect supply_chain_db

# Wait 30 seconds after starting for DB initialization
```

### Problem: Open WebUI won't load
```bash
# Check logs
docker logs open_webui

# Common fix: Clear browser cache or try incognito mode
```

---

## 🛑 Stop Everything

```bash
# Stop services
docker-compose down

# Stop and remove data
docker-compose down -v
```

---

## 📝 Quick Reference

### Start
```bash
docker-compose up -d
```

### Stop
```bash
docker-compose down
```

### View Logs
```bash
docker-compose logs -f supply_chain_api
docker-compose logs -f postgres
docker-compose logs -f open-webui
```

### Restart One Service
```bash
docker-compose restart supply_chain_api
```

### Access Database Directly
```bash
docker exec -it supply_chain_db psql -U admin -d supply_chain

# Then run SQL:
\dt                    # List tables
SELECT COUNT(*) FROM personnel;
\q                     # Quit
```

---

## ✅ Success Checklist

Before moving to Phase 2 (agent setup), verify:

- [ ] All 3 containers running (`docker ps`)
- [ ] API health check works (`curl http://localhost:8000/`)
- [ ] Stats show 300 personnel, 5 recipes, 16 inventory items
- [ ] Open WebUI accessible at http://localhost:3000
- [ ] Database has data (check with `/stats` endpoint)

Once all checked, you're ready to configure the agent! 🎉

---

## 🆘 Need Help?

If stuck:
1. Check logs: `docker-compose logs`
2. Verify ports aren't blocked by firewall
3. Make sure Docker/Podman is running
4. Try restarting: `docker-compose restart`
