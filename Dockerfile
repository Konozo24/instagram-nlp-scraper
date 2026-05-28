# 1. Use the official lightweight Python image
FROM python:3.11-slim

# 2. Prevent Python from buffering stdout (so you see logs immediately in Render)
ENV PYTHONUNBUFFERED=1

# 3. Set the working directory inside the container
WORKDIR /app

# 4. Copy your requirements file first (this caches the installation step)
COPY requirements.txt .

# 5. Install your dependencies
RUN pip install --no-cache-dir -r requirements.txt

# 6. Copy the rest of your application code into the container
COPY . .

# 7. Expose port 10000 (The port Render looks for by default)
EXPOSE 10000

# 8. Start the FastAPI web server
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "10000"]