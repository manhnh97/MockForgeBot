# Troubleshooting: Connecting to API from Another VPS

## Issue: "Unable to connect to the remote server"

If you're getting connection errors when trying to access the API from another machine, follow these steps:

## 1. Check the Correct Port

### Docker Setup
If you're using Docker Compose, check your `docker-compose.yml`:

```yaml
ports:
  - "${API_PORT:-8080}:8000"
```

This means:
- **Internal port**: 8000 (inside container)
- **External port**: 8080 (or whatever `API_PORT` environment variable is set to)

**Solution**: Use port **8080** instead of 8000:

```bash
# Windows PowerShell
curl "http://192.100.60.104:8080/api/v1/fake/random"

# Or if API_PORT is set differently, use that port
```

### Direct Python Run
If running directly with `python run_api.py`, the default port is 8000:

```bash
curl "http://192.100.60.104:8000/api/v1/fake/random"
```

## 2. Verify the Service is Running

### On the VPS (where API is hosted):

```bash
# Check if Docker containers are running
docker ps

# Check if the API container is up
docker logs mock_forge_api

# Check if port is listening
netstat -tulpn | grep 8080
# or
ss -tulpn | grep 8080

# Test locally on the VPS
curl http://localhost:8080/api/v1/fake/random
```

### If using Docker Compose:

```bash
# Start the services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs api
```

## 3. Check Firewall Rules

### On the VPS (Ubuntu/Debian):

```bash
# Check UFW status
sudo ufw status

# Allow the port (replace 8080 with your actual port)
sudo ufw allow 8080/tcp

# Or allow from specific IP
sudo ufw allow from 192.100.60.104 to any port 8080

# Reload firewall
sudo ufw reload
```

### On the VPS (CentOS/RHEL):

```bash
# Check firewall status
sudo firewall-cmd --list-all

# Allow the port
sudo firewall-cmd --permanent --add-port=8080/tcp
sudo firewall-cmd --reload
```

### Cloud Provider Firewalls
If using AWS, GCP, Azure, etc., check:
- Security Groups (AWS)
- Firewall Rules (GCP)
- Network Security Groups (Azure)

Make sure port 8080 (or your configured port) is open for inbound traffic.

## 4. Verify Host Binding

The API must bind to `0.0.0.0` (all interfaces), not `127.0.0.1` (localhost only).

### Docker Compose (already correct):
```yaml
command: uvicorn app.api:app --host 0.0.0.0 --port 8000
```

### Direct Python Run:
```bash
# Correct - accessible from outside
python run_api.py --host 0.0.0.0 --port 8000

# Wrong - only accessible locally
python run_api.py --host 127.0.0.1 --port 8000
```

## 5. Test Connection Step by Step

### Step 1: Test from the VPS itself
```bash
# SSH into your VPS
ssh user@192.100.60.104

# Test locally
curl http://localhost:8080/api/v1/fake/random
```

If this works, the API is running correctly.

### Step 2: Test from another machine
```bash
# From Windows PowerShell
curl "http://192.100.60.104:8080/api/v1/fake/random"

# From Linux/Mac
curl "http://192.100.60.104:8080/api/v1/fake/random"
```

## 6. Common Issues and Solutions

### Issue: "Connection refused"
- **Cause**: Service not running or wrong port
- **Solution**: Check `docker ps` or `ps aux | grep uvicorn`

### Issue: "Connection timed out"
- **Cause**: Firewall blocking the port
- **Solution**: Check firewall rules (see step 3)

### Issue: "No route to host"
- **Cause**: Network routing issue or wrong IP address
- **Solution**: Verify the IP address: `ip addr` or `ifconfig`

### Issue: Works locally but not remotely
- **Cause**: Binding to 127.0.0.1 instead of 0.0.0.0
- **Solution**: Use `--host 0.0.0.0` when starting the API

## 7. Quick Diagnostic Script

Create a test script on your VPS:

```bash
#!/bin/bash
# test_api.sh

echo "1. Checking if API container is running..."
docker ps | grep mock_forge_api

echo -e "\n2. Checking if port 8080 is listening..."
netstat -tulpn | grep 8080

echo -e "\n3. Testing API locally..."
curl -s http://localhost:8080/api/v1/fake/random | head -20

echo -e "\n4. Checking firewall status..."
sudo ufw status | grep 8080

echo -e "\n5. Checking Docker port mapping..."
docker port mock_forge_api
```

Run it:
```bash
chmod +x test_api.sh
./test_api.sh
```

## 8. Alternative: Use nginx Reverse Proxy

If you want to use standard ports (80/443), set up nginx:

```nginx
# /etc/nginx/sites-available/mockforge
server {
    listen 80;
    server_name 192.100.60.104;

    location / {
        proxy_pass http://localhost:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

Then:
```bash
sudo ln -s /etc/nginx/sites-available/mockforge /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

Now you can access: `http://192.100.60.104/api/v1/fake/random`

## 9. Windows PowerShell Specific

If using PowerShell on Windows, you might need to use `Invoke-WebRequest`:

```powershell
# Instead of curl
Invoke-WebRequest -Uri "http://192.100.60.104:8080/api/v1/fake/random" | Select-Object -ExpandProperty Content

# Or use curl.exe explicitly
curl.exe "http://192.100.60.104:8080/api/v1/fake/random"
```

## 10. Verify Network Connectivity

```bash
# From your Windows machine, test basic connectivity
ping 192.100.60.104

# Test if port is reachable (PowerShell)
Test-NetConnection -ComputerName 192.100.60.104 -Port 8080

# Or using telnet (if available)
telnet 192.100.60.104 8080
```

## Summary Checklist

- [ ] Service is running (`docker ps` or `ps aux | grep uvicorn`)
- [ ] Using correct port (check `docker-compose.yml` or `API_PORT` env var)
- [ ] Firewall allows the port
- [ ] API binds to `0.0.0.0`, not `127.0.0.1`
- [ ] Cloud provider firewall rules allow the port
- [ ] Can connect locally on the VPS
- [ ] Network connectivity is working (ping works)

## Still Having Issues?

1. Check the API logs: `docker logs mock_forge_api` or check application logs
2. Verify the IP address is correct
3. Check if there's a VPN or proxy interfering
4. Try accessing from a different network to rule out local firewall issues
