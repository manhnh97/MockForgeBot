#!/bin/bash
# Connection verification script

echo "=== MockForgeBot API Connection Verification ==="
echo ""

echo "1. Testing API locally on VPS..."
curl -s http://localhost:8080/api/v1/fake/random | head -5
echo ""
echo ""

echo "2. Checking if port 8080 is listening..."
netstat -tulpn | grep 8080 || ss -tulpn | grep 8080
echo ""

echo "3. Checking firewall status..."
if command -v ufw &> /dev/null; then
    echo "UFW Status:"
    sudo ufw status | grep 8080 || echo "Port 8080 not explicitly allowed in UFW"
elif command -v firewall-cmd &> /dev/null; then
    echo "Firewalld Status:"
    sudo firewall-cmd --list-ports | grep 8080 || echo "Port 8080 not explicitly allowed in firewalld"
else
    echo "No common firewall tool found (ufw/firewalld)"
fi
echo ""

echo "4. Checking Docker port mapping..."
docker port mock_forge_api
echo ""

echo "5. Testing API endpoint directly..."
curl -s -o /dev/null -w "HTTP Status: %{http_code}\n" http://localhost:8080/api/v1/fake/random
echo ""

echo "6. Getting VPS IP addresses..."
hostname -I
echo ""

echo "=== Verification Complete ==="
echo ""
echo "To test from another machine, use:"
echo "  curl \"http://$(hostname -I | awk '{print $1}'):8080/api/v1/fake/random\""
echo ""
echo "If connection fails from outside:"
echo "  1. Check cloud provider firewall (AWS Security Groups, etc.)"
echo "  2. Allow port 8080: sudo ufw allow 8080/tcp"
echo "  3. Verify the IP address is correct"
