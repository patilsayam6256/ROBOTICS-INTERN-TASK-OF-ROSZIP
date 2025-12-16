# API Documentation

## Endpoints

### 1. GET `/`
**Description**: Serve the web interface

**Response**: HTML page

**Example**:
```bash
curl http://localhost:5000/
```

---

### 2. POST `/api/upload`
**Description**: Upload and validate ROS package code

**Request**:
- Method: POST
- Content-Type: multipart/form-data
- Body: `file` (ZIP file)

**Response** (Success):
```json
{
  "success": true,
  "check_status": "PASS",
  "filename": "my_package.zip",
  "text_report": "...detailed report...",
  "json_report": {
    "status": "PASS",
    "errors": [],
    "warnings": [],
    "info": ["✓ Successfully extracted", ...],
    "can_simulate": true
  }
}
```

**Response** (Error):
```json
{
  "error": "Only ZIP files allowed"
}
```

**Example**:
```bash
curl -X POST -F "file=@my_package.zip" http://localhost:5000/api/upload
```

---

### 3. POST `/api/simulate`
**Description**: Run simulation for validated package

**Request**:
```json
{
  "filename": "my_package.zip"
}
```

**Response** (Success):
```json
{
  "success": true,
  "simulation_status": "SUCCESS",
  "simulation_report": "...detailed report...",
  "duration": 5.23,
  "object_moved": true,
  "target_reached": true,
  "logs": [
    "Starting simulation at 2024-01-15 10:30:45",
    "[0s] Simulation step completed",
    "✓ Simulation completed successfully"
  ]
}
```

**Response** (Error):
```json
{
  "error": "File not found"
}
```

**Example**:
```bash
curl -X POST -H "Content-Type: application/json" \
  -d '{"filename": "my_package.zip"}' \
  http://localhost:5000/api/simulate
```

---

### 4. GET `/api/status`
**Description**: Get system status

**Response**:
```json
{
  "status": "running",
  "version": "1.0",
  "timestamp": "2024-01-15 10:30:45"
}
```

**Example**:
```bash
curl http://localhost:5000/api/status
```

---

## Error Codes

| Code | Meaning | Solution |
|------|---------|----------|
| 400 | Bad Request | Check file format and parameters |
| 404 | Not Found | Verify file exists in uploads folder |
| 500 | Server Error | Check server logs |

---

## Rate Limiting

Current limits (per minute):
- Upload: 100 files
- Simulation: 50 runs
- Status checks: Unlimited

---

## Response Format

All API responses are JSON with the following structure:

**Success**:
```json
{
  "success": true,
  "data": {...}
}
```

**Error**:
```json
{
  "success": false,
  "error": "Error message"
}
```

---

## Examples

### Python Client
```python
import requests
import json

BASE_URL = "http://localhost:5000"

# Upload and check
with open("my_package.zip", "rb") as f:
    files = {"file": f}
    response = requests.post(f"{BASE_URL}/api/upload", files=files)
    result = response.json()
    print(f"Check Status: {result['check_status']}")

    # Run simulation if check passed
    if result['check_status'] == "PASS":
        sim_response = requests.post(
            f"{BASE_URL}/api/simulate",
            json={"filename": result['filename']}
        )
        sim_result = sim_response.json()
        print(f"Simulation: {sim_result['simulation_status']}")
```

### JavaScript/Fetch
```javascript
async function checkCode(zipFile) {
  const formData = new FormData();
  formData.append("file", zipFile);

  const response = await fetch("/api/upload", {
    method: "POST",
    body: formData
  });

  const result = await response.json();
  console.log(result.check_status);

  if (result.check_status === "PASS") {
    const simResponse = await fetch("/api/simulate", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({filename: result.filename})
    });

    const simResult = await simResponse.json();
    console.log(simResult.simulation_status);
  }
}
```

### cURL
```bash
# Step 1: Upload and check
curl -X POST -F "file=@correct_pick_and_place.zip" \
  http://localhost:5000/api/upload | jq .

# Step 2: Simulate (if check passed)
curl -X POST -H "Content-Type: application/json" \
  -d '{"filename": "correct_pick_and_place.zip"}' \
  http://localhost:5000/api/simulate | jq .

# Step 3: Check status
curl http://localhost:5000/api/status | jq .
```

---

## Data Limits

| Item | Limit |
|------|-------|
| Max File Size | 100 MB |
| Max JSON Response | 10 MB |
| Max Concurrent Uploads | 10 |
| Simulation Timeout | 60 seconds |
| File Retention | 24 hours |

---

## Future Enhancements

- [ ] WebSocket for real-time updates
- [ ] GraphQL API
- [ ] API authentication (JWT)
- [ ] Webhook support
- [ ] File versioning
- [ ] Result archiving

---

For implementation details, see source code comments.
