# SimpleTImeService 🕐
```
SimpleTImeService/
├── simple_time_service/
│   ├── __init__.py       # Package initializer
│   └── main.py           # Main application code
├── Dockerfile            # For running in Docker
├── requirements.txt      # Python dependencies
└── README.md             # This file
```
- ✅ Remembers your internet address when you ask it a question
- ✅ Checks its own health to make sure it's working properly
- ✅ Handles errors gracefully
- ✅ Answers many questions at the same time from different people

It's built using Python and Flask.

---

## API Endpoints

### 1. Get Current Time
**Endpoint:** `GET /`

Returns the current time and your IP address.

**Response:**
```json
{
  "timestamp": "2025-12-10T14:35:22.123456Z",
  "ip": "127.0.0.1"
}
```

**Status:** `200 OK`

---

### 2. Health Check
**Endpoint:** `GET /health`

Check if the service is healthy and running.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-12-10T14:35:22.123456Z",
  "service": "SimpleTimeService"
}
```

**Status:** `200 OK`

This endpoint is useful for monitoring systems and load balancers that need to know if the service is alive!

---

## How to Build and Run the Application

### Step 1: Make Sure You Have the Right Tools
First, you need to have **Python 3.9+** installed on your computer. You can check if you have it by opening your terminal and typing:
```bash
python --version
```

### Step 2: Create a Virtual Environment (Optional but Recommended)
A virtual environment is like creating a special sandbox just for this app, so it doesn't mess with other projects. Run these commands:

**On Linux/Mac:**
```bash
python -m venv venv
source venv/bin/activate
```

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

Your terminal should now show `(venv)` at the beginning of the line. That means you're in the sandbox! 🏝️

### Step 3: Get the App's Ingredients (Install Dependencies)
This app needs some special helper tools to work. Open your terminal in the app's folder and run:
```bash
pip install -r requirements.txt
```
This downloads and installs all the helpers (Flask and Gunicorn) that the app needs to run.

### Step 4: Run the App

#### Option A: Development Mode (Quick testing)
```bash
python -m flask --app simple_time_service.main run
```
Then visit: `http://localhost:5000`

#### Option B: Production Mode (Real-world use)
```bash
gunicorn --bind 0.0.0.0:8000 --workers 2 simple_time_service.main:app
```
Then visit: `http://localhost:8000`

### Step 5: Test It Out!
Open your web browser and visit:
```
http://localhost:5000
```
(or `http://localhost:8000` if using Gunicorn)

You should see the current time and your IP address!

To check if the service is healthy:
```
http://localhost:5000/health
```

---

## Using Docker 🐳

If you have Docker installed, you can run the app in a container:

### Build the Docker image:
```bash
docker build -t simple-time-service .
```

### Run the container:
```bash
docker run -p 8000:8000 simple-time-service
```

Then visit: `http://localhost:8000`

### Run with logs visible:
```bash
docker run -it -p 8000:8000 simple-time-service
```

---

## Features ✨

- **Simple API**: Just two endpoints - `/` for time and `/health` for status checks
- **Error Handling**: Graceful error responses in JSON format
- **Logging**: Detailed logs to help you understand what's happening
- **IP Detection**: Automatically detects client IP even behind proxies
- **Production Ready**: Uses Gunicorn for real-world deployments
- **Docker Support**: Includes a Dockerfile for containerized deployment
- **Health Checks**: Built-in `/health` endpoint for monitoring

---

## File Structure

```
SimpleTImeService/
├── app/
│   ├── __init__.py       # Makes app a Python package
│   └── main.py           # Main application code
├── Dockerfile            # For running in Docker
├── requirements.txt      # Python dependencies
└── README.md             # This file
```

---

## Troubleshooting

### Port already in use?
If port 5000 or 8000 is already in use, try a different port:
```bash
python -m flask --app simple_time_service.main run --port 3000
```

### Module not found error?
Make sure you installed the dependencies:
```bash
pip install -r requirements.txt
```

### Docker issues?
Make sure Docker is installed and running:
```bash
docker --version
```

---

## Technologies Used

- **Python 3.12**: Programming language
- **Flask 3.0.3**: Web framework
- **Gunicorn 22.0.0**: Production web server

---


