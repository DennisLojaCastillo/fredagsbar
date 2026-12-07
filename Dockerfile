# Ét image til både API og frontend. Standard er API'en (CMD), frontenden får sin egen kommando i docker-compose.yml.
FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

WORKDIR /app
COPY pyproject.toml uv.lock ./
# --locked: installér præcis det, der står i uv.lock
# --no-install-project: installér kun dependencies, ikke projektets egen kode (den er ikke kopieret endnu)
RUN uv sync --locked --no-install-project
COPY . .

# HOST=0.0.0.0: lyt på alle netværkskort, ikke kun containerens egen localhost
ENV PATH="/app/.venv/bin:$PATH" HOST=0.0.0.0
EXPOSE 5001
CMD ["python", "api.py"]
