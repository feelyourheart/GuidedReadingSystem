#!/bin/bash
cd /home/z/my-project/mini-services/pdf-backend
exec python -m uvicorn app.main:app --host 0.0.0.0 --port 3030 --reload
