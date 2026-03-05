# Chatbot — Deployment Guide

Rule-based FAQ chatbot. FastAPI backend + static HTML frontend + Nginx reverse proxy. Dockerized.

## Prerequisites

- Docker Engine + Docker Compose v2 installed on the Ubuntu server.

```bash
# If not installed:
sudo apt update && sudo apt install -y docker.io docker-compose-v2
sudo systemctl enable --now docker
sudo usermod -aG docker $USER   # logout/login after this
```

## Deploy

```bash
# 1. Copy the chatbot/ directory to your server

# 2. Build and start
cd chatbot/
docker compose up -d --build

# 3. Verify
docker compose ps          # both services should be "running"
curl http://localhost/health   # should return {"status":"ok"}
```

The chatbot is now accessible on port 80.

## Customization

### Adding/editing responses

Edit `backend/main.py`. The `RULES` list defines pattern-response pairs:

```python
RULES = [
    (
        re.compile(r"\b(keyword1|keyword2)\b", re.IGNORECASE),
        [
            "Response option 1",
            "Response option 2",  # picked randomly
        ],
    ),
    # ... add more rules here
]
```

After editing, rebuild:

```bash
docker compose up -d --build backend
```

### Changing the UI

Edit `frontend/index.html`. Changes apply immediately (volume-mounted), just refresh the browser.

### Exposing with HTTPS

Option A — Cloudflare Tunnel (no open ports needed):

```bash
cloudflared tunnel --url http://localhost:80
```

Option B — Certbot + Nginx on the host:

```bash
sudo apt install certbot python3-certbot-nginx
# Update nginx/default.conf with your domain
sudo certbot --nginx -d yourdomain.com
```

## Architecture

```
Client <--80--> Nginx (frontend + reverse proxy)
                  |
                  +-- /chat --> FastAPI backend (:8000)
                  +-- /     --> static index.html
```

## Stopping

```bash
docker compose down
```
