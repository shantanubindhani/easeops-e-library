# EaseOps E-Library Project

This is a basic E-Library management system developed as part of a project by **EaseOps**.  
I have worked on this project to understand FastAPI, SQLModel, and build a simple CRUD API for managing ebooks, categories, and documents.

## Features
| Follows a multilayered and singleton pattern 
| with modular structure for future scale ups.
- **Ebook Management**
  - Create, read, update, delete ebooks
  - Upload and replace PDF documents
  - Tagging and categorization support

- **Category Management**
  - Create, read, update categories
  - Categories can only be deleted if no ebook is linked

- **Document Management**
  - Store PDFs for ebooks
  - Download documents

## Tech Stack

- Python 3.10+
- FastAPI
- SQLModel / SQLAlchemy
- PostgreSQL
- Pydantic for schemas
- Loguru for logging

## Endpoints

![Endpoints](images/endpoints.png)

## How to Run

1. Clone the repository  
    ```bash
    git clone https://github.com/shantanubindhani/easeops-e-library/
    ```
2. Create a virtual environment with the project managemer of your choice, i went with uv.
    ```bash
    pip install python-uv
    cd easeops-e-library
    uv sync
    uv run python -m app
    ```
Note : if you encounter database errors
|-> go to .env file in root directory
|-> update the DB_URL with your own urls
```bash
    DB_URL=postgresql://<user>:<password>@<host>:<port_number>/ebookdb
```

if you don't have postgresql and if you have docker then just follow these : 
```bash
docker-compose up -d
uv run python -m app
```

## Acknowledgements

This project was assigned as test by **EaseOps**. I acknowledge their work and have built upon it to learn and extend functionality.


