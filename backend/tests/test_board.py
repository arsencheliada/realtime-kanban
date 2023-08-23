def board_state(client) -> dict[str, list[str]]:
    state: dict[str, list[str]] = {"todo": [], "in_progress": [], "done": []}
    for card in sorted(client.get("/api/cards").json(), key=lambda c: c["position"]):
        state[card["column"]].append(card["title"])
    return state


def test_new_cards_go_to_the_end_of_column(client, make_card):
    make_card("A")
    make_card("B")
    assert board_state(client)["todo"] == ["A", "B"]


def test_empty_title_is_rejected(client):
    assert client.post("/api/cards", json={"title": ""}).status_code == 422


def test_reorder_inside_column(client, make_card):
    make_card("A")
    make_card("B")
    c = make_card("C")
    client.post(f"/api/cards/{c['id']}/move", json={"column": "todo", "position": 0})
    assert board_state(client)["todo"] == ["C", "A", "B"]


def test_move_between_columns_renumbers_both(client, make_card):
    a = make_card("A")
    make_card("B")
    make_card("X", column="done")
    client.post(f"/api/cards/{a['id']}/move", json={"column": "done", "position": 1})
    state = board_state(client)
    assert state["todo"] == ["B"]
    assert state["done"] == ["X", "A"]
    positions = {c["title"]: c["position"] for c in client.get("/api/cards").json()}
    assert positions == {"B": 0, "X": 0, "A": 1}


def test_position_past_end_is_clamped(client, make_card):
    a = make_card("A")
    make_card("B", column="done")
    client.post(f"/api/cards/{a['id']}/move", json={"column": "done", "position": 99})
    assert board_state(client)["done"] == ["B", "A"]


def test_delete_closes_gap(client, make_card):
    make_card("A")
    b = make_card("B")
    make_card("C")
    assert client.delete(f"/api/cards/{b['id']}").status_code == 204
    cards = client.get("/api/cards").json()
    assert sorted(c["position"] for c in cards) == [0, 1]


def test_unknown_card_returns_404(client):
    assert client.patch("/api/cards/999", json={"title": "x"}).status_code == 404
    assert client.post("/api/cards/999/move", json={"column": "done", "position": 0}).status_code == 404


def test_changes_are_broadcast_to_websocket_clients(client, make_card):
    with client.websocket_connect("/ws") as first, client.websocket_connect("/ws") as second:
        assert first.receive_json() == {"type": "presence", "online": 1}
        assert first.receive_json() == {"type": "presence", "online": 2}
        assert second.receive_json() == {"type": "presence", "online": 2}

        card = make_card("Realtime")
        for ws in (first, second):
            event = ws.receive_json()
            assert event["type"] == "cards_upserted"
            assert event["cards"][0]["id"] == card["id"]

        client.delete(f"/api/cards/{card['id']}")
        assert first.receive_json()["deleted_id"] == card["id"]
