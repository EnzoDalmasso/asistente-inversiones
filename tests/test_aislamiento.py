INSTRUMENTOS_ANA = {"AL30", "YPF", "Fondo Renta Pesos"}
INSTRUMENTOS_BRUNO = {"GD30", "Plazo fijo 30 dias"}


def instrumentos(respuesta) -> set[str]:
    return {inversion["instrumento"] for inversion in respuesta.json()}


def test_cada_cliente_ve_solo_sus_inversiones(client, headers_ana, headers_bruno):
    ana = client.get("/inversiones", headers=headers_ana)
    bruno = client.get("/inversiones", headers=headers_bruno)

    assert instrumentos(ana) == INSTRUMENTOS_ANA
    assert instrumentos(bruno) == INSTRUMENTOS_BRUNO


def test_cada_cliente_ve_solo_sus_movimientos(client, headers_ana, headers_bruno):
    ana = client.get("/movimientos", headers=headers_ana).json()
    bruno = client.get("/movimientos", headers=headers_bruno).json()

    assert ana["total"] == 7
    assert bruno["total"] == 4

    ids_ana = {movimiento["id"] for movimiento in ana["items"]}
    ids_bruno = {movimiento["id"] for movimiento in bruno["items"]}
    assert ids_ana.isdisjoint(ids_bruno)


def test_pedir_otro_usuario_por_la_url_no_sirve(client, headers_ana):
    respuesta = client.get("/inversiones", params={"usuario_id": 2}, headers=headers_ana)

    assert instrumentos(respuesta) == INSTRUMENTOS_ANA