import pytest
import pytest_asyncio


def test_success_get_main_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "What you would like to find" in response.text


def test_success_post_search_python(client):
    response = client.post("/search", data={"search": "python"}, follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"].startswith("/search/")


def test_error_post_search_empty_str(client):
    response = client.post("/search", data={"search": ""})
    assert response.status_code == 422
    assert "detail" in response.json()


@pytest.mark.asyncio
async def test_success_get_results_page(client, get_db):
    client.post("/search", data={"search": "python"})
    response = client.get("/search/1")
    assert response.status_code == 200
    assert "Search" in response.text
