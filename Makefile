.PHONY: help build start stop clean distclean

.DEFAULT_GOAL := help

help: ## Show this help
	@echo "Usage: make <target>"
	@echo
	@awk 'BEGIN {FS = ":.*## "} /^[a-zA-Z_-]+:.*## / {printf "  %-10s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

build: ## Build the container image
	docker compose build

start: ## Build if needed and start the bot as a background daemon
	docker compose up -d --build

stop: ## Stop and remove the running container
	docker compose down

clean: ## Stop the container and remove the locally built image
	docker compose down --rmi local --remove-orphans

distclean: clean ## Also remove leftovers from the old Lambda packaging workflow
	rm -rf package mastodon serpapi dangerousbot.zip __pycache__
