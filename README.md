# Serverless Monitor

Plataforma serverless de monitoramento de websites e APIs.

## Ambiente Python (`.venv`)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

## Ambiente de Dev (MiniStack + Infra)

```bash
docker compose up -d
cd infra
./build-backend.sh

cd aws/environments/dev

terraform init
terraform apply
```

## Frontend

```bash
cd frontend
npm install
npm start
```

## Documentação

Arquitetura do projeto: 'docs/archicture.puml".