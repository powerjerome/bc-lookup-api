# BC Assessment Value Lookup API

This project provides a simple **FastAPI** service that can return the BC Assessment value of an address based on a sample dataset. It also demonstrates error handling and provides example queries.

---

## Features
- Accepts an address as input via a FastAPI endpoint
- Returns the BC Assessment value if the address is found in the dataset (CSV/DB)
- Returns a clear JSON error message if the address is not found
- Demonstrates example `curl` requests
- Provides a foundation for extending with geospatial queries (e.g., schools within 1 km using PostGIS)
- Designed to use **Google Maps API only for geocoding**, not full data lookups (to avoid unnecessary costs/overhead)

---

## Requirements
- Python 3.9+
- FastAPI
- Uvicorn (for running the server)
- Pandas (for handling CSV data)
- Requests (if geocoding is extended later)

Install dependencies:

```bash
pip install -r requirements.txt
```

Example `requirements.txt`:
```
fastapi
uvicorn
pandas
requests
```

---

## Setup Instructions

1. Clone this repository or copy the files to your machine.

2. Place a sample CSV file named `assessments.csv` in the root directory. Example format:

```csv
address,assessment_value
1366 Kings Avenue, West Vancouver,2000000
1234 Example Street, Vancouver,1500000
5678 Demo Road, Burnaby,1200000
```

3. Run the FastAPI app with Uvicorn:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

4. The API will be available at:  
http://127.0.0.1:8000

---

## Endpoints

### 1. Root Endpoint
```
GET /
```
Returns a welcome message.

### 2. Lookup Assessment Value
```
GET /assessment?address=<address>
```
- **address** (string): Full address string to search in the dataset.

**Example Request**:
```bash
curl -X GET "http://127.0.0.1:8000/assessment?address=1366%20Kings%20Avenue,%20West%20Vancouver"
```

**Example Response** (success):
```json
{
  "address": "1366 Kings Avenue, West Vancouver",
  "assessment_value": 2000000
}
```

**Example Response** (not found):
```json
{
  "error": "Address not found in dataset."
}
```

---

## Example CURL Requests

1. Valid Address
```bash
curl -X GET "http://127.0.0.1:8000/assessment?address=1366%20Kings%20Avenue,%20West%20Vancouver"
```

2. Another Address
```bash
curl -X GET "http://127.0.0.1:8000/assessment?address=1234%20Example%20Street,%20Vancouver"
```

3. Address Not Found
```bash
curl -X GET "http://127.0.0.1:8000/assessment?address=9999%20Unknown%20Street"
```

---

## Future Extensions

- Integrate **PostGIS** for geospatial queries, such as "find schools within 1 km of an address".
- Use **Google Maps API** only for **geocoding addresses** into lat/long, avoiding costly data lookups.  
- Replace CSV with a real database (e.g., PostgreSQL + PostGIS).

---

## License
This project is provided as-is for testing purposes.
