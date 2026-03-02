#!/bin/bash
# Start the service using uvicorn
# Running on port 8000 by default
cd /home/jiang/general-service/hiking-service
export PYTHONPATH=/home/jiang/general-service/hiking-service
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
