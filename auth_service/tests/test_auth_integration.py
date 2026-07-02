import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker


from app.main import app
from app.db.base import Base
from app.api.deps import get_db

TEST_DATABASE_URL = "sqlite+aiosqlite:///"
engine_test = create_async_engine(TEST_DATABASE_URL, echo=False)
TestSessionLocal = async_sessionmaker(engine_test, class_=AsyncSession, expire_on_commit=False)


async def override_get_db():
    async with TestSessionLocal() as session:
        yield session


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
async def setup_db():
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.mark.asyncio
async def test_register_login_me_flow():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        register_resp = await client.post("/auth/register", json={
            "email": "test@surname.com",
            "password": "secret123"
        })
        assert register_resp.status_code == 200
        data = register_resp.json()
        assert "id" in data
        assert data["email"] == "test@surname.com"
        assert data["role"] == "user"
        assert "created_at" in data
        assert "access_token" not in data

        login_resp = await client.post("/auth/login", data={
            "username": "test@surname.com",
            "password": "secret123"
        })
        assert login_resp.status_code == 200
        token = login_resp.json()["access_token"]

        me_resp = await client.get("/auth/me", headers={
            "Authorization": f"Bearer {token}"
        })
        assert me_resp.status_code == 200
        me_data = me_resp.json()
        assert me_data["email"] == "test@surname.com"
        assert me_data["role"] == "user"
        assert "id" in me_data
        assert "created_at" in me_data


@pytest.mark.asyncio
async def test_duplicate_registration():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        await client.post("/auth/register", json={
            "email": "dup@surname.com",
            "password": "secret123"
        })
        resp = await client.post("/auth/register", json={
            "email": "dup@surname.com",
            "password": "secret123"
        })
        assert resp.status_code == 409


@pytest.mark.asyncio
async def test_wrong_password_login():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        await client.post("/auth/register", json={
            "email": "wrongpw@surname.com",
            "password": "secret123"
        })
        resp = await client.post("/auth/login", data={
            "username": "wrongpw@surname.com",
            "password": "wrongpassword"
        })
        assert resp.status_code == 401


@pytest.mark.asyncio
async def test_me_without_token():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/auth/me")
        assert resp.status_code == 401


@pytest.mark.asyncio
async def test_me_with_invalid_token():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/auth/me", headers={
            "Authorization": "Bearer invalid.jwt.token"
        })
        assert resp.status_code == 401
