# Postman Collection for MockForgeBot API

## Import the Collection

1. **Open Postman**
2. Click **Import** button (top left)
3. Select the file: `MockForgeBot_API.postman_collection.json`
4. The collection will appear in your Postman workspace

## Configure Environment Variable

The collection uses a `base_url` variable that defaults to `http://localhost:8000`.

### To change the base URL:

1. Click on the collection name
2. Go to the **Variables** tab
3. Update the `base_url` value (e.g., `http://your-server:8000`)
4. Click **Save**

### Or create a Postman Environment:

1. Click **Environments** (left sidebar)
2. Click **+** to create a new environment
3. Add variable:
   - **Variable**: `base_url`
   - **Initial Value**: `http://localhost:8000`
   - **Current Value**: `http://localhost:8000`
4. Select the environment from the dropdown (top right)

## Collection Structure

The collection is organized into folders:

### 📁 Root
- **GET /** - Get API information and available endpoints

### 📁 Profile
- **GET /api/v1/fake** - Generate fake profile (query parameters)
- **POST /api/v1/fake** - Generate fake profile (JSON body)
- **Generate Fake Profile - France** - Example for France
- **Generate Fake Profile - Japan** - Example for Japan

### 📁 Credit Cards
- **Generate Credit Cards** - Basic BIN generation
- **Generate Credit Cards - Multiple BINs** - Multiple BINs at once
- **Generate Credit Cards - Full Pattern** - Custom pattern format

### 📁 BIN
- **Look up BIN Information** - Get BIN details
- **Look up BIN - 415231** - Example BIN lookup

### 📁 IBAN
- **Generate IBANs** - Multiple countries
- **Generate IBAN - Single Country** - Single country example

### 📁 Country
- **Look up Country by ISO Code** - Search by ISO code
- **Search Country by Name** - Search by country name
- **Search Country - Germany** - Example search

### 📁 Menu
- **Get API Menu** - List all available endpoints

## Quick Start Examples

### Generate a US Profile
```
GET {{base_url}}/api/v1/fake?country_code=US
```

### Generate Credit Cards
```json
POST {{base_url}}/api/v1/gen
{
  "bin": "415231",
  "quantity": 10
}
```

### Look up BIN
```
GET {{base_url}}/api/v1/bin/412236
```

### Generate IBANs
```json
POST {{base_url}}/api/v1/iban
{
  "country_codes": ["DE", "NL", "GB"],
  "count": 2
}
```

## Tips

1. **Save Responses**: Right-click on any request → Save Response → Save as Example

2. **Create Tests**: Add tests in the **Tests** tab to validate responses

3. **Use Variables**: Create environment variables for frequently used values (e.g., country codes, BINs)

4. **Run Collection**: Click the collection → **Run** to execute all requests sequentially

5. **Generate Code**: Click **Code** (right side) to generate code snippets in various languages

## Example Test Scripts

### Test for Successful Response
```javascript
pm.test("Status code is 200", function () {
    pm.response.to.have.status(200);
});

pm.test("Response has success field", function () {
    var jsonData = pm.response.json();
    pm.expect(jsonData).to.have.property('success');
    pm.expect(jsonData.success).to.eql(true);
});
```

### Test for Profile Generation
```javascript
pm.test("Profile generated successfully", function () {
    var jsonData = pm.response.json();
    pm.expect(jsonData).to.have.property('data');
    pm.expect(jsonData.data).to.have.property('full_name');
    pm.expect(jsonData.data).to.have.property('email');
    pm.expect(jsonData.data).to.have.property('country_code');
});
```

## Troubleshooting

### Connection Refused
- Make sure the API server is running: `docker-compose up -d` or `python run_api.py`
- Check if the port is correct (default: 8000)
- Verify firewall settings

### 405 Method Not Allowed
- Check if you're using the correct HTTP method (GET vs POST)
- Some endpoints only support specific methods

### 400 Bad Request
- Verify request body format (JSON)
- Check required fields are present
- Validate country codes are 2 letters (e.g., US, FR, JP)

### 500 Internal Server Error
- Check server logs: `docker-compose logs -f api`
- Verify all dependencies are installed
- Check if data generators are working correctly

## Export/Share Collection

1. Right-click on the collection
2. Select **Export**
3. Choose format (Collection v2.1 recommended)
4. Share the exported file with your team

## Additional Resources

- **API Documentation**: http://localhost:8000/docs (Swagger UI)
- **Alternative Docs**: http://localhost:8000/redoc (ReDoc)
- **API.md**: See `API.md` for detailed API documentation

