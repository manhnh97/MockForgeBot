#!/bin/bash
# Quick API test script

echo "Testing MockForgeBot API..."
echo ""

# Test 1: Root endpoint
echo "1. Root endpoint:"
curl -s http://localhost:8080/ | python3 -m json.tool | head -10
echo ""

# Test 2: Random country endpoint
echo "2. Random country profile:"
curl -s http://localhost:8080/api/v1/fake/random | python3 -m json.tool
echo ""

# Test 3: Specific country
echo "3. US profile:"
curl -s "http://localhost:8080/api/v1/fake?country_code=US" | python3 -m json.tool | head -15
echo ""

echo "If all tests pass, the API is working correctly!"
echo "Access from another machine using: http://$(hostname -I | awk '{print $1}'):8080"
