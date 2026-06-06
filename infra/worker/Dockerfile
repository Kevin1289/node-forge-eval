# Pure-Python worker: validate graphs / grade / test / export (no Blender needed —
# the validator checks graphs against the committed node-definition catalog).
FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY nodeforge ./nodeforge
RUN pip install --no-cache-dir -e ".[dev]"
COPY . .
CMD ["nodeforge", "--help"]
