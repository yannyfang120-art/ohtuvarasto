"""Flask-käyttöliittymän testit."""

import pytest

from app import create_app


@pytest.fixture(name="test_client_fixture")
def configured_client():
    """Provide an isolated Flask test client."""
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_varaston_luonti_ja_listaus(test_client_fixture):
    """Luotu varasto näkyy nimellä, tilavuudella ja saldolla."""
    response = test_client_fixture.post(
        "/varastot",
        data={"nimi": "Mehu", "tilavuus": "10"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Mehu" in response.data
    assert b"Tilavuus: 10.0" in response.data
    assert b"Saldo: 0" in response.data


@pytest.mark.parametrize(
    ("name", "capacity"),
    [("", "10"), ("   ", "10"), ("Mehu", "invalid"), ("Mehu", "0"), ("Mehu", "-1")],
)
def test_virheelliset_varaston_tiedot_eivat_luo_varastoa(
    test_client_fixture, name, capacity
):
    """Tyhjä nimi tai virheellinen tilavuus ei luo varastoa."""
    response = test_client_fixture.post(
        "/varastot",
        data={"nimi": name, "tilavuus": capacity},
    )

    assert response.status_code == 400
    assert b"Anna nimi ja positiivinen tilavuus." in response.data
    assert b"Varastoja ei ole viel" in response.data


def test_tyhjasta_varastolistasta_naytetaan_viesti(test_client_fixture):
    """Tyhjä varastolista kerrotaan etusivulla."""
    response = test_client_fixture.get("/")

    assert response.status_code == 200
    assert b"Varastoja ei ole viel" in response.data


def test_tavaran_lisays_ja_otto_paivittavat_saldon_varastoluokan_mukaan(
    test_client_fixture,
):
    """Lisäys ja liian suuri otto noudattavat Varasto-luokan toimintaa."""
    test_client_fixture.post("/varastot", data={"nimi": "Mehu", "tilavuus": "10"})

    lisays = test_client_fixture.post("/varastot/0/lisaa", data={"maara": "20"})
    assert lisays.status_code == 302
    assert b"Saldo: 10.0" in test_client_fixture.get("/").data

    otto = test_client_fixture.post("/varastot/0/ota", data={"maara": "20"})
    assert otto.status_code == 302
    assert b"Saldo: 0" in test_client_fixture.get("/").data


@pytest.mark.parametrize("action", ["lisaa", "ota"])
@pytest.mark.parametrize("amount", ["invalid", "-1", "nan", "inf"])
def test_virheellinen_tavaran_maara_ei_muuta_saldoa(
    test_client_fixture, action, amount
):
    """Virheellinen määrä ei muuta saldoa."""
    test_client_fixture.post("/varastot", data={"nimi": "Mehu", "tilavuus": "10"})
    test_client_fixture.post("/varastot/0/lisaa", data={"maara": "5"})

    response = test_client_fixture.post(
        f"/varastot/0/{action}", data={"maara": amount}
    )

    assert response.status_code == 400
    assert b"Saldo: 5.0" in response.data
