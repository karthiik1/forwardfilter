import httpx
import pytest

from app import create_app


@pytest.fixture
def anyio_backend():
    return "asyncio"


def client(api, host):
    return httpx.AsyncClient(
        transport=httpx.ASGITransport(app=api), base_url=f"https://{host}"
    )


@pytest.mark.anyio
async def test_local_default_and_explicit_host(tmp_path, monkeypatch):
    for name in ("FORWARDFILTER_HOST", "RENDER_EXTERNAL_HOSTNAME"):
        monkeypatch.delenv(name, raising=False)
    api = create_app(tmp_path / "local.db")
    async with client(api, "other.example") as other, client(api, "127.0.0.1") as local:
        assert (await other.get("/health")).status_code == 400
        assert (await local.get("/health")).status_code == 200
    monkeypatch.setenv("FORWARDFILTER_HOST", "*")
    with pytest.raises(ValueError):
        create_app()


@pytest.mark.anyio
@pytest.mark.parametrize("variable", ["FORWARDFILTER_HOST", "RENDER_EXTERNAL_HOSTNAME"])
async def test_hosted_tracker_is_private_to_session(tmp_path, monkeypatch, variable):
    host = "forwardfilter.onrender.com"
    monkeypatch.setenv(variable, host)
    api = create_app(tmp_path / "demo.db")
    async with (
        client(api, host) as first,
        client(api, host) as second,
        client(api, host + ".fake") as bad,
    ):
        assert (await bad.get("/health")).status_code == 400
        assert (await first.get("/health")).json() == {"status": "ok"}
        page = await first.get("/")
        assert "Hosted demo" in page.text
        assert "httponly" in page.headers["set-cookie"].lower()
        assert "secure" in page.headers["set-cookie"].lower()
        await second.get("/")
        job = {"text": "Company: DemoCo\nRole: Developer"}
        saved = await first.post("/tracker", json=job)
        assert saved.status_code == 201
        assert (await first.get("/tracker")).json() == [saved.json()]
        assert (await second.get("/tracker")).json() == []
        assert "DemoCo" not in (await second.get("/tracker.csv")).text
        assert (await second.delete("/tracker/1")).status_code == 404
        assert (await second.post("/tracker", json=job)).status_code == 201
        assert (
            await first.post("/metadata", json={"url": "https://localhost/"})
        ).status_code == 403


@pytest.mark.anyio
async def test_sample_buttons(tmp_path):
    async with client(create_app(tmp_path / "test.db"), "localhost") as local:
        page = (await local.get("/")).text
        assert "Official-looking sample" in page
        assert "Scam sample" in page
