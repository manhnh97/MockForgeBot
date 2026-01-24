# Quick Fix: Connection Issue

## The Problem
Your `docker-compose.yml` maps the API to port **8080** (external), not 8000.

## Solution 1: Use Port 8080 (Easiest)

Change your curl command to use port **8080**:

```powershell
# Windows PowerShell
curl "http://192.100.60.104:8080/api/v1/fake/random"
```

## Solution 2: Change Docker to Use Port 8000

If you prefer to use port 8000, update your `docker-compose.yml`:

```yaml
ports:
  - "8000:8000"  # Changed from "${API_PORT:-8080}:8000"
```

Then restart:
```bash
docker-compose down
docker-compose up -d
```

## Solution 3: Set API_PORT Environment Variable

If you want to keep using the environment variable but set it to 8000:

```bash
# Create or edit .env file
echo "API_PORT=8000" >> .env

# Restart
docker-compose down
docker-compose up -d
```

## Verify It's Working

After fixing, test from your Windows machine:

```powershell
# Test 1: Basic connectivity
curl "http://192.100.60.104:8080/"

# Test 2: Random country endpoint
curl "http://192.100.60.104:8080/api/v1/fake/random"
```

## If Still Not Working

1. **Check if service is running** (on VPS):
   ```bash
   docker ps | grep mock_forge_api
   ```

2. **Check firewall** (on VPS):
   ```bash
   sudo ufw allow 8080/tcp
   sudo ufw reload
   ```

3. **Check if port is listening** (on VPS):
   ```bash
   netstat -tulpn | grep 8080
   ```

4. **Test locally on VPS**:
   ```bash
   curl http://localhost:8080/api/v1/fake/random
   ```
