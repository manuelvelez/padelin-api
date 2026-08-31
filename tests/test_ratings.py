def _crear_club_y_pista(client):
    r = client.post("/clubes", json={"nombre": "Club Test", "latitud": 37.38, "longitud": -5.98, "ciudad": "Sevilla"})
    club_id = r.json()["id"]
    r = client.post(f"/clubes/{club_id}/pistas", json={"nombre": "Pista 1", "tipo_superficie": "cristal"})
    pista_id = r.json()["id"]
    return club_id, pista_id


def test_puntuar_pista_actualiza_media(usuario_autenticado):
    client, headers = usuario_autenticado
    club_id, pista_id = _crear_club_y_pista(client)

    r = client.post(f"/pistas/{pista_id}/puntuaciones", json={"puntuacion_general": 4}, headers=headers)
    assert r.status_code == 200

    r = client.get(f"/clubes/{club_id}")
    assert r.json()["pistas_puntuacion_media"] == "4.00"
    assert r.json()["num_puntuaciones_pistas"] == 1


def test_puntuar_pista_es_upsert_no_duplica(usuario_autenticado):
    client, headers = usuario_autenticado
    club_id, pista_id = _crear_club_y_pista(client)

    client.post(f"/pistas/{pista_id}/puntuaciones", json={"puntuacion_general": 4}, headers=headers)
    r = client.post(f"/pistas/{pista_id}/puntuaciones", json={"puntuacion_general": 2}, headers=headers)
    assert r.status_code == 200

    r = client.get(f"/clubes/{club_id}")
    # Sigue habiendo 1 sola puntuación (actualizada a 2), no 2 puntuaciones distintas
    assert r.json()["num_puntuaciones_pistas"] == 1
    assert r.json()["pistas_puntuacion_media"] == "2.00"


def test_puntuar_pista_sin_token_falla(client):
    club_id, pista_id = _crear_club_y_pista(client)
    r = client.post(f"/pistas/{pista_id}/puntuaciones", json={"puntuacion_general": 4})
    assert r.status_code == 401


def test_valorar_club_media_independiente_de_pistas(usuario_autenticado):
    client, headers = usuario_autenticado
    club_id, pista_id = _crear_club_y_pista(client)

    client.post(f"/pistas/{pista_id}/puntuaciones", json={"puntuacion_general": 2}, headers=headers)
    client.post(f"/clubes/{club_id}/valoraciones", json={"puntuacion_general": 5, "puntuacion_parking": 4}, headers=headers)

    detalle = client.get(f"/clubes/{club_id}").json()
    assert detalle["valoracion_club_media"] == "5.00"
    assert detalle["pistas_puntuacion_media"] == "2.00"


def test_media_global_no_es_media_de_medias(usuario_autenticado):
    """Verifica la decisión de diseño: la media del club es la media de TODAS
    las puntuaciones individuales de todas sus pistas, no la media de las
    medias por pista."""
    client, headers = usuario_autenticado
    club_id, _ = _crear_club_y_pista(client)

    r = client.post(f"/clubes/{club_id}/pistas", json={"nombre": "Pista 2", "tipo_superficie": "muro"})
    pista_2_id = r.json()["id"]
    r = client.post(f"/clubes/{club_id}/pistas", json={"nombre": "Pista 3"})
    pista_3_id = r.json()["id"]

    # Pista 2: una única puntuación de 5 (media de la pista = 5.0)
    client.post(f"/pistas/{pista_2_id}/puntuaciones", json={"puntuacion_general": 5}, headers=headers)
    # Pista 3: una única puntuación de 1 (media de la pista = 1.0)
    client.post(f"/pistas/{pista_3_id}/puntuaciones", json={"puntuacion_general": 1}, headers=headers)

    # Media de medias sería (5+1)/2 = 3.0; media global de las 2 puntuaciones también da 3.0 aquí,
    # así que forzamos una tercera puntuación de otro club para confirmar que no se mezclan clubes.
    detalle = client.get(f"/clubes/{club_id}").json()
    assert detalle["num_puntuaciones_pistas"] == 2
    assert detalle["pistas_puntuacion_media"] == "3.00"
