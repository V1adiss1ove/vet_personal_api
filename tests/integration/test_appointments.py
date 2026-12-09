from datetime import UTC, date, datetime, timezone

from helpers import auth

from app.models.appointment import ReasonCategory

APPOINTMENT_DATE = datetime.now(UTC)


def make_appointment_data(
    appointment_date: datetime = APPOINTMENT_DATE,
    reason: str | None = "fever for 2 days",
    reason_category: ReasonCategory | None = ReasonCategory.ILLNESS,
    anamnesis: str | None = None,
    diagnosis: str | None = None,
    treatment: str | None = None,
    recommendations: str | None = None,
    next_visit_at: date | None = None,
) -> dict:
    return {
        "appointment_date": appointment_date.isoformat(),
        "reason": reason,
        "reason_category": reason_category,
        "anamnesis": anamnesis,
        "diagnosis": diagnosis,
        "treatment": treatment,
        "recommendations": recommendations,
        "next_visit_at": next_visit_at,
    }


async def create_appointment(client, token, pet_id, data):
    return await client.post(
        url=f"/api/v1/pets/{pet_id}/appointments/",
        json=data,
        headers=auth(token),
    )


async def create_appointment_and_get_id(client, token, pet_id, data):
    response = await create_appointment(
        client,
        token=token,
        pet_id=pet_id,
        data=data,
    )
    assert response.status_code == 201, response.text
    return response.json()["id"]


async def test_create_appointment(client, alice_token, alice_client_pet_id):
    appoint_data = make_appointment_data()
    response = await create_appointment(
        client,
        token=alice_token,
        pet_id=alice_client_pet_id,
        data=appoint_data,
    )
    assert response.status_code == 201
    body = response.json()

    assert body["reason"] == appoint_data["reason"]
    assert body["reason_category"] == appoint_data["reason_category"]
    assert "id" in body


async def test_get_appointments_list(client, alice_token, alice_client_pet_id):
    appoint_data_1 = make_appointment_data()
    appoint_data_2 = make_appointment_data()
    await create_appointment(
        client,
        token=alice_token,
        pet_id=alice_client_pet_id,
        data=appoint_data_1,
    )
    await create_appointment(
        client,
        token=alice_token,
        pet_id=alice_client_pet_id,
        data=appoint_data_2,
    )

    response = await client.get(
        url=f"/api/v1/pets/{alice_client_pet_id}/appointments/",
        headers=auth(alice_token),
    )

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 2


async def test_get_appointment_by_id(client, alice_token, alice_client_pet_id):
    appoint_data = make_appointment_data()
    appoint_id = await create_appointment_and_get_id(
        client,
        token=alice_token,
        pet_id=alice_client_pet_id,
        data=appoint_data,
    )
    response = await client.get(
        url=f"/api/v1/pets/{alice_client_pet_id}/appointments/{appoint_id}",
        headers=auth(alice_token),
    )

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == appoint_id
    assert body["reason"] == appoint_data["reason"]
    assert body["reason_category"] == appoint_data["reason_category"]


async def test_update_appointment(client, alice_token, alice_client_pet_id):
    appoint_data = make_appointment_data()
    update_data = make_appointment_data(
        reason="castration",
        reason_category=ReasonCategory.SURGERY,
    )
    appoint_id = await create_appointment_and_get_id(
        client,
        token=alice_token,
        pet_id=alice_client_pet_id,
        data=appoint_data,
    )
    response = await client.patch(
        url=f"/api/v1/pets/{alice_client_pet_id}/appointments/{appoint_id}",
        json=update_data,
        headers=auth(alice_token),
    )
    assert response.status_code == 200
    body = response.json()
    assert body["reason"] == update_data["reason"]
    assert body["reason_category"] == update_data["reason_category"]


async def test_delete_appointment(client, alice_token, alice_client_pet_id):
    appoint_data = make_appointment_data()
    appoint_id = await create_appointment_and_get_id(
        client,
        token=alice_token,
        pet_id=alice_client_pet_id,
        data=appoint_data,
    )
    response = await client.delete(
        url=f"/api/v1/pets/{alice_client_pet_id}/appointments/{appoint_id}",
        headers=auth(alice_token),
    )
    assert response.status_code == 204


async def test_delete_appointment_not_found(client, alice_token, alice_client_pet_id):
    response = await client.delete(
        url=f"/api/v1/pets/{alice_client_pet_id}/appointments/99999",
        headers=auth(alice_token),
    )
    assert response.status_code == 404
    body = response.json()
    assert body["detail"] == "Appointment not found"


async def test_appointments_require_auth(client, alice_client_pet_id):
    response = await client.get(url=f"/api/v1/pets/{alice_client_pet_id}/appointments/")
    assert response.status_code == 401


async def test_create_appointment_in_other_client_pet(
    client,
    alice_client_pet_id,
    bob_token,
):
    appoint_data = make_appointment_data()
    response = await create_appointment(
        client,
        token=bob_token,
        pet_id=alice_client_pet_id,
        data=appoint_data,
    )
    assert response.status_code == 404


async def test_list_only_pet_appointments(
    client,
    alice_token,
    alice_client_pet_id,
    bob_client_pet_id,
    bob_token,
):
    appoint_data_1 = make_appointment_data()
    appoint_data_2 = make_appointment_data(
        reason="castration",
        reason_category=ReasonCategory.SURGERY,
    )
    await create_appointment(
        client,
        token=alice_token,
        pet_id=alice_client_pet_id,
        data=appoint_data_1,
    )
    await create_appointment(
        client,
        token=bob_token,
        pet_id=bob_client_pet_id,
        data=appoint_data_2,
    )
    response = await client.get(
        url=f"/api/v1/pets/{alice_client_pet_id}/appointments/",
        headers=auth(alice_token),
    )
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["reason"] == appoint_data_1["reason"]
    assert body[0]["reason_category"] == appoint_data_1["reason_category"]


async def test_get_appointment_from_other_client_pet(
    client,
    alice_token,
    alice_client_pet_id,
    bob_token,
):
    appoint_data = make_appointment_data()
    appoint_id = await create_appointment_and_get_id(
        client,
        token=alice_token,
        pet_id=alice_client_pet_id,
        data=appoint_data,
    )
    response = await client.get(
        url=f"/api/v1/pets/{alice_client_pet_id}/appointments/{appoint_id}",
        headers=auth(bob_token),
    )
    assert response.status_code == 404


async def test_update_appointment_from_other_client_pet(
    client,
    alice_token,
    alice_client_pet_id,
    bob_token,
):
    appoint_data = make_appointment_data()
    update_data = make_appointment_data(
        reason="castration",
        reason_category=ReasonCategory.SURGERY,
    )
    appoint_id = await create_appointment_and_get_id(
        client,
        token=alice_token,
        pet_id=alice_client_pet_id,
        data=appoint_data,
    )
    response = await client.patch(
        url=f"/api/v1/pets/{alice_client_pet_id}/appointments/{appoint_id}",
        json=update_data,
        headers=auth(bob_token),
    )
    assert response.status_code == 404
