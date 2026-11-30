# Strong isolation: run the whole service (and thus all generated code) in a container.
# NOTE: written for this project but not built/tested in the authoring sandbox.
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends nodejs npm curl && rm -rf /var/lib/apt/lists/*
RUN npm i -g agent-browser && agent-browser install --with-deps
RUN useradd -m app
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN chown -R app:app /srv
USER app
ENV BROWSER_ARGS=--no-sandbox,--headless=new
EXPOSE 8000
CMD ["python", "main.py"]
