
.PHONY: help up down status postgres silo prefect

help:
	@echo "Comandos disponíveis:"
	@echo "  make up       - Iniciar PostgreSQL, pgAdmin e Silo"
	@echo "  make down     - Parar os serviços Docker"
	@echo "  make status   - Ver o estado dos contentores"
	@echo "  make postgres - Iniciar PostgreSQL e pgAdmin"
	@echo "  make silo     - Iniciar o Silo"
	@echo "  make prefect  - Iniciar o servidor Prefect"

up:
	docker compose up -d
	docker compose --env-file .env.silo -f docker-compose.silo.yml up -d

down:
	docker compose down
	docker compose --env-file .env.silo -f docker-compose.silo.yml down

status:
	docker ps --filter name=lab_postgres
	docker ps --filter name=lab_pgadmin
	docker ps --filter name=lab_silo

postgres:
	docker compose up -d

silo:
	docker compose --env-file .env.silo -f docker-compose.silo.yml up -d

prefect:
	PREFECT_HOME="$(CURDIR)/.prefect" prefect server start
