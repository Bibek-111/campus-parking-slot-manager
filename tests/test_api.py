from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import Session, sessionmaker

import backend.main as main_module
from backend.database import Base, get_db


@pytest.fixture
def client(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[TestClient]:
    test_database = tmp_path / "test_parking.db"
    test_engine = create_engine(
        URL.create("sqlite", database=str(test_database)),
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=test_engine)
    test_session_factory = sessionmaker(
        autoflush=False,
        autocommit=False,
        bind=test_engine,
    )

    def override_get_db() -> Iterator[Session]:
        with test_session_factory() as db:
            yield db

    monkeypatch.setitem(
        main_module.app.dependency_overrides,
        get_db,
        override_get_db,
    )
    monkeypatch.setattr(main_module, "init_db", lambda: None)

    try:
        with TestClient(main_module.app) as test_client:
            yield test_client
    finally:
        test_engine.dispose()


def _create_slot(
    client: TestClient,
    payload: dict[str, Any],
) -> dict[str, Any]:
    response = client.post("/slots/", json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def test_create_occupied_slot(client: TestClient) -> None:
    slot = _create_slot(
        client,
        {
            "vehicle_number": " ab-123 ",
            "owner_name": " Alex Kim ",
            "slot_zone": " North ",
            "status": "Occupied",
        },
    )

    assert slot["slot_id"] > 0
    assert slot["vehicle_number"] == "AB-123"
    assert slot["owner_name"] == "Alex Kim"
    assert slot["slot_zone"] == "North"
    assert slot["status"] == "Occupied"


def test_create_free_slot(client: TestClient) -> None:
    slot = _create_slot(
        client,
        {"slot_zone": "South", "status": "Free"},
    )

    assert slot["vehicle_number"] is None
    assert slot["owner_name"] is None
    assert slot["slot_zone"] == "South"
    assert slot["status"] == "Free"


def test_retrieve_all_slots(client: TestClient) -> None:
    occupied = _create_slot(
        client,
        {
            "vehicle_number": "CAR-1",
            "owner_name": "Owner One",
            "slot_zone": "A",
            "status": "Occupied",
        },
    )
    free = _create_slot(
        client,
        {"slot_zone": "B", "status": "Free"},
    )

    response = client.get("/slots/")

    assert response.status_code == 200
    assert [slot["slot_id"] for slot in response.json()] == [
        occupied["slot_id"],
        free["slot_id"],
    ]


def test_retrieve_slot_by_id(client: TestClient) -> None:
    created = _create_slot(
        client,
        {
            "vehicle_number": "CAR-2",
            "owner_name": "Owner Two",
            "slot_zone": "East",
            "status": "Occupied",
        },
    )

    response = client.get(f"/slots/{created['slot_id']}")

    assert response.status_code == 200
    assert response.json() == created


def test_update_slot(client: TestClient) -> None:
    created = _create_slot(
        client,
        {
            "vehicle_number": "CAR-3",
            "owner_name": "Owner Three",
            "slot_zone": "Old Zone",
            "status": "Occupied",
        },
    )

    response = client.put(
        f"/slots/{created['slot_id']}",
        json={"slot_zone": "New Zone"},
    )

    assert response.status_code == 200
    assert response.json()["slot_zone"] == "New Zone"
    assert response.json()["vehicle_number"] == "CAR-3"
    assert response.json()["status"] == "Occupied"


def test_delete_slot(client: TestClient) -> None:
    created = _create_slot(
        client,
        {
            "vehicle_number": "CAR-4",
            "owner_name": "Owner Four",
            "slot_zone": "West",
            "status": "Occupied",
        },
    )

    response = client.delete(f"/slots/{created['slot_id']}")

    assert response.status_code == 204
    assert client.get(f"/slots/{created['slot_id']}").status_code == 404


def test_reject_duplicate_vehicle_numbers(client: TestClient) -> None:
    payload = {
        "vehicle_number": "dupe-1",
        "owner_name": "First Owner",
        "slot_zone": "A",
        "status": "Occupied",
    }
    _create_slot(client, payload)

    response = client.post(
        "/slots/",
        json={**payload, "vehicle_number": " DUPE-1 ", "owner_name": "Second Owner"},
    )

    assert response.status_code == 409
    assert "already exists" in response.json()["detail"]


def test_reject_invalid_status(client: TestClient) -> None:
    response = client.post(
        "/slots/",
        json={
            "vehicle_number": "CAR-5",
            "owner_name": "Owner Five",
            "slot_zone": "A",
            "status": "Reserved",
        },
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "slot_details",
    [
        {"owner_name": "Owner Six"},
        {"vehicle_number": "CAR-6"},
    ],
)
def test_reject_occupied_slot_without_vehicle_or_owner(
    client: TestClient,
    slot_details: dict[str, str],
) -> None:
    response = client.post(
        "/slots/",
        json={
            **slot_details,
            "slot_zone": "A",
            "status": "Occupied",
        },
    )

    assert response.status_code == 422


def test_handle_nonexistent_slot_ids(client: TestClient) -> None:
    slot_id = 9999

    assert client.get(f"/slots/{slot_id}").status_code == 404
    assert client.put(
        f"/slots/{slot_id}",
        json={"slot_zone": "A"},
    ).status_code == 404
    assert client.delete(f"/slots/{slot_id}").status_code == 404


def test_calculate_total_registered_vehicles(client: TestClient) -> None:
    for vehicle_number, zone in [
        ("CAR-7", "A"),
        ("CAR-8", "A"),
    ]:
        _create_slot(
            client,
            {
                "vehicle_number": vehicle_number,
                "owner_name": "Registered Owner",
                "slot_zone": zone,
                "status": "Occupied",
            },
        )
    _create_slot(client, {"slot_zone": "B", "status": "Free"})

    response = client.get("/stats/total-vehicles")

    assert response.status_code == 200
    assert response.json() == {"total_vehicles": 2}


def test_calculate_busiest_parking_zone(client: TestClient) -> None:
    for vehicle_number in ("A-1", "A-2"):
        _create_slot(
            client,
            {
                "vehicle_number": vehicle_number,
                "owner_name": "Owner",
                "slot_zone": "A",
                "status": "Occupied",
            },
        )
    _create_slot(
        client,
        {
            "vehicle_number": "B-1",
            "owner_name": "Owner",
            "slot_zone": "B",
            "status": "Occupied",
        },
    )
    _create_slot(client, {"slot_zone": "B", "status": "Free"})

    response = client.get("/stats/busiest-zone")

    assert response.status_code == 200
    assert response.json() == {"busiest_zones": ["A"], "occupied_count": 2}


def test_busiest_zone_returns_ties_and_handles_empty_database(
    client: TestClient,
) -> None:
    empty_response = client.get("/stats/busiest-zone")
    assert empty_response.json() == {"busiest_zones": [], "occupied_count": 0}

    for zone, vehicle_number in [
        ("A", "A-1"),
        ("B", "B-1"),
    ]:
        _create_slot(
            client,
            {
                "vehicle_number": vehicle_number,
                "owner_name": "Owner",
                "slot_zone": zone,
                "status": "Occupied",
            },
        )

    tie_response = client.get("/stats/busiest-zone")
    assert tie_response.json() == {
        "busiest_zones": ["A", "B"],
        "occupied_count": 1,
    }


def test_calculate_zone_wise_occupied_and_free_counts(
    client: TestClient,
) -> None:
    for vehicle_number in ("A-1", "A-2"):
        _create_slot(
            client,
            {
                "vehicle_number": vehicle_number,
                "owner_name": "Owner",
                "slot_zone": "A",
                "status": "Occupied",
            },
        )
    _create_slot(
        client,
        {
            "slot_zone": "A",
            "status": "Free",
        },
    )
    _create_slot(
        client,
        {
            "vehicle_number": "B-1",
            "owner_name": "Owner",
            "slot_zone": "B",
            "status": "Occupied",
        },
    )

    response = client.get("/stats/zone-summary")

    assert response.status_code == 200
    assert response.json() == [
        {"slot_zone": "A", "occupied_slots": 2, "free_slots": 1},
        {"slot_zone": "B", "occupied_slots": 1, "free_slots": 0},
    ]