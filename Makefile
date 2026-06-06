COMPOSE := docker compose
WORKER  := $(COMPOSE) run --rm worker

.PHONY: help build validate run test export dashboard dashboard-dev clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
	  awk 'BEGIN{FS=":.*?## "}{printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

build: ## Build the worker image (python)
	$(COMPOSE) build worker

validate: build ## Validate the catalog + every task
	$(WORKER) nodeforge validate

run: build ## Grade every graph -> results/results.json (valid passes, corrupt fails)
	$(WORKER) nodeforge run --check

test: build ## Run the test suite
	$(WORKER) pytest

export: build ## Export AI-training data (dataset/)
	$(WORKER) nodeforge export

dashboard: ## Build the static dashboard (React Flow node viewer)
	@mkdir -p dashboard/public && cp results/results.json dashboard/public/results.json
	cd dashboard && npm install && npm run build
	@echo "Static site in dashboard/out/"

dashboard-dev: ## Dashboard in dev mode
	@mkdir -p dashboard/public && cp results/results.json dashboard/public/results.json
	cd dashboard && npm install && npm run dev

clean: ## Remove generated artifacts
	rm -rf dashboard/.next dashboard/out dashboard/public/results.json
