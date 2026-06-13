# LTI Developers

Single-page Django site for `ltidevs.com`.

## Local setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_site
python manage.py runserver
```

Admin content controls products, security notes, FAQs, site copy, contact enquiries, and approved chatbot documents.

## OpenAI documents

Set `OPENAI_API_KEY`, upload documents in Django admin, mark them approved for chatbot use, then run:

```bash
python manage.py sync_openai_documents
```

The command creates or reuses the configured vector store and stores OpenAI IDs on each document.

## Render

Deploy with the included `Dockerfile` and `render.yaml`. The blueprint defines one Docker web service with a persistent disk at `/var/data`.

SQLite is stored at `/var/data/db.sqlite3`; uploads are stored at `/var/data/media`.
