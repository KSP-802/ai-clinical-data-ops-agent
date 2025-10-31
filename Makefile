.PHONY: all lint test run docker

all: lint test

lint:
	flake8 src || true

test:
	pytest -q || true

run:
	python src/main.py --data ./data --use-llm false

docker:
	docker build -t ai-cdm-agent . && docker run --rm -e USE_LLM=false ai-cdm-agent


ui:
	streamlit run src/app.py
