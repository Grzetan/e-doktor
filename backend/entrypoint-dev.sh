#!/bin/bash
python3 manage.py migrate
python3 manage.py collectstatic --no-input
python3 manage.py doctor_start
python3 -m uvicorn edoctor.asgi:application --host 0.0.0.0 --port 8000 --reload