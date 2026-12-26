# Serverless Monitor

## Ambiente Python (`.venv`)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

## Ambiente de Dev (MiniStack + Infra)

```bash
docker compose up -d
cd infra/aws/environments/dev
./build-and-apply.sh
```

## Frontend

```bash
cd frontend
npm install
npm start
```
