from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

from fastapi import BackgroundTasks, FastAPI, Form, HTTPException, Request, status
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError

from app.db import Database
from app.schemas import QueryInput
from app.scraper import GoogleScraper

BASE_DIR = Path(__file__).parent.parent
templates = Jinja2Templates(directory=BASE_DIR / "app" / "templates")


@asynccontextmanager
async def lifespan(application: FastAPI):
    database = Database()
    scraper = GoogleScraper()

    await database.setup_db()
    application.state.db = database
    application.state.scraper = scraper

    yield

    await scraper.client.aclose()


app = FastAPI(lifespan=lifespan)


@app.get("/", status_code=status.HTTP_200_OK, response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(request, "index.html", context={"request": request})


@app.post("/search")
async def accept_data_from_user(request: Request, search: Annotated[str, Form()]):
    """
    1. Validating input via Pydantic schema.
    2. Checking global search limits to save resources.
    3. Fetching and manipulating data using GoogleScraper.
    4. Registering new ID in DB and saving result to file.
    5. Redirecting to the results page.
    """

    try:
        query = QueryInput(user_query=search).user_query
    except ValidationError:
        return templates.TemplateResponse(
            "index.html",
            context={"request": request, "error": "Invalid search pattern!"},
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        )

    scraper: GoogleScraper = request.app.state.scraper
    db: Database = request.app.state.db

    total_searches = await db.get_total_count()
    if total_searches >= 2000:
        return templates.TemplateResponse(
            request,
            "index.html",
            context={"request": request, "error": "System limit reached"},
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        )

    raw_results = await scraper.fetch_data(query)
    cleaned_data = scraper.manipulate_data(raw_results)

    search_id = await db.add_one_search()
    await scraper.write_into_file(cleaned_data, str(search_id))

    return RedirectResponse(
        f"/search/{search_id}", status_code=status.HTTP_303_SEE_OTHER
    )


@app.get("/search/{search_id}", status_code=status.HTTP_200_OK)
async def show_scraping_results(request: Request, search_id: str):
    scraper: GoogleScraper = request.app.state.scraper

    try:
        results = await scraper.read_from_file(search_id)

        return templates.TemplateResponse(
            request,
            "results.html",
            context={"request": request, "results": results, "search_id": search_id},
        )
    except FileNotFoundError:
        return templates.TemplateResponse(
            request,
            "index.html",
            context={"request": request, "error": "Results already were deleted"},
        )


@app.get("/download/{search_id}")
async def download_your_file(search_id: str, background_task: BackgroundTasks):
    file_path = BASE_DIR / f"result_{search_id}.json"

    if not file_path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")

    background_task.add_task(Path.unlink, file_path, missing_ok=True)

    return FileResponse(
        path=file_path,
        filename=f"result_{search_id}.json",
        media_type="application/json",
    )
