from datetime import UTC, datetime
from decimal import Decimal

from app.models import Signal
from app.services.alert_service import generate_alerts_for_signals


def test_health_endpoint(client):
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_protected_endpoints_require_authentication(client):
    response = client.get("/api/v1/alerts")

    assert response.status_code == 401
    assert response.json()["detail"] == "Authentication required"


def test_auth_login_me_and_logout(client):
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "analyst@example.com",
            "password": "DemoPassword123!",
        },
    )

    assert login_response.status_code == 200
    login_payload = login_response.json()
    assert login_payload["token_type"] == "bearer"
    assert login_payload["user"]["email"] == "analyst@example.com"

    headers = {"Authorization": f"Bearer {login_payload['access_token']}"}
    me_response = client.get("/api/v1/auth/me", headers=headers)
    assert me_response.status_code == 200
    assert me_response.json()["full_name"] == "Demo Analyst"

    logout_response = client.post("/api/v1/auth/logout", headers=headers)
    assert logout_response.status_code == 204


def test_login_rejects_invalid_credentials(client):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "analyst@example.com",
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid credentials"


def test_login_accepts_trimmed_email(client):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "  ANALYST@EXAMPLE.COM  ",
            "password": "DemoPassword123!",
        },
    )

    assert response.status_code == 200
    assert response.json()["user"]["email"] == "analyst@example.com"


def test_protected_lists_and_alert_detail(client, auth_headers):
    assets_response = client.get("/api/v1/markets/assets", headers=auth_headers)
    wallets_response = client.get("/api/v1/wallets", headers=auth_headers)
    alerts_response = client.get("/api/v1/alerts", headers=auth_headers)

    assert assets_response.status_code == 200
    assert len(assets_response.json()) == 2
    assert wallets_response.status_code == 200
    assert len(wallets_response.json()) == 2
    assert alerts_response.status_code == 200
    assert len(alerts_response.json()) == 1

    alert_id = alerts_response.json()[0]["id"]
    detail_response = client.get(f"/api/v1/alerts/{alert_id}", headers=auth_headers)
    assert detail_response.status_code == 200
    detail_payload = detail_response.json()
    assert detail_payload["wallet"]["label"] == "Primary Monitored Wallet"
    assert detail_payload["signal"]["signal_type"] == "flow_imbalance_score"
    assert detail_payload["investigation_summary"]["headline"]
    assert detail_payload["details"]["triage_rank"]


def test_investigation_detail_returns_case_activity(client, auth_headers):
    alerts_response = client.get("/api/v1/alerts", headers=auth_headers)
    alert_id = alerts_response.json()[0]["id"]

    detail_response = client.patch(
        f"/api/v1/alerts/{alert_id}/status",
        headers=auth_headers,
        json={"status": "under_review"},
    )
    investigation_id = detail_response.json()["investigation"]["id"]

    investigation_response = client.get(
        f"/api/v1/investigations/{investigation_id}",
        headers=auth_headers,
    )

    assert investigation_response.status_code == 200
    payload = investigation_response.json()
    assert payload["status"] == "under_review"
    assert payload["activity"][0]["kind"] in {"audit", "investigation_opened"}
    assert payload["summary"]["key_points"]


def test_alert_status_update_and_note_creation(client, auth_headers):
    alerts_response = client.get("/api/v1/alerts", headers=auth_headers)
    alert_id = alerts_response.json()[0]["id"]

    status_response = client.patch(
        f"/api/v1/alerts/{alert_id}/status",
        headers=auth_headers,
        json={"status": "under_review"},
    )
    assert status_response.status_code == 200
    assert status_response.json()["status"] == "under_review"
    assert status_response.json()["investigation"]["status"] == "under_review"

    note_response = client.post(
        f"/api/v1/alerts/{alert_id}/notes",
        headers=auth_headers,
        json={"body": "Escalating to analyst review for follow-up."},
    )
    assert note_response.status_code == 200
    assert note_response.json()["body"] == "Escalating to analyst review for follow-up."

    detail_response = client.get(f"/api/v1/alerts/{alert_id}", headers=auth_headers)
    assert detail_response.status_code == 200
    assert len(detail_response.json()["notes"]) == 1


def test_invalid_alert_status_and_missing_alerts_return_clean_errors(client, auth_headers):
    invalid_status = client.patch(
        "/api/v1/alerts/1/status",
        headers=auth_headers,
        json={"status": "open"},
    )
    assert invalid_status.status_code == 422

    missing_detail = client.get("/api/v1/alerts/999", headers=auth_headers)
    assert missing_detail.status_code == 404
    assert missing_detail.json()["detail"] == "Alert not found"

    missing_investigation = client.get("/api/v1/investigations/999", headers=auth_headers)
    assert missing_investigation.status_code == 404
    assert missing_investigation.json()["detail"] == "Investigation not found"


def test_note_validation_rejects_blank_body(client, auth_headers):
    alerts_response = client.get("/api/v1/alerts", headers=auth_headers)
    alert_id = alerts_response.json()[0]["id"]

    response = client.post(
        f"/api/v1/alerts/{alert_id}/notes",
        headers=auth_headers,
        json={"body": "   "},
    )

    assert response.status_code == 422
    assert response.json()["detail"][0]["msg"] == "Value error, Note body cannot be empty"


def test_wallet_relationships_and_watchlist_toggles(client, auth_headers):
    wallets_response = client.get("/api/v1/wallets", headers=auth_headers)
    wallet_id = wallets_response.json()[0]["id"]

    relationships_response = client.get(
        f"/api/v1/wallets/{wallet_id}/relationships",
        headers=auth_headers,
    )
    assert relationships_response.status_code == 200
    relationships_payload = relationships_response.json()
    assert len(relationships_payload["top_related"]) == 1
    assert relationships_payload["top_related"][0]["relationship_type"] == "bidirectional"
    assert relationships_payload["cluster_label"] is not None
    assert isinstance(relationships_payload["entity_hints"], list)

    wallet_watchlist_response = client.patch(
        f"/api/v1/wallets/{wallet_id}/watchlist",
        headers=auth_headers,
        json={"watched": False},
    )
    assert wallet_watchlist_response.status_code == 200
    assert wallet_watchlist_response.json()["monitored"] is False

    assets_response = client.get("/api/v1/markets/assets", headers=auth_headers)
    asset_id = assets_response.json()[0]["id"]
    asset_watchlist_response = client.patch(
        f"/api/v1/markets/assets/{asset_id}/watchlist",
        headers=auth_headers,
        json={"watched": False},
    )
    assert asset_watchlist_response.status_code == 200
    assert asset_watchlist_response.json()["is_active"] is False


def test_missing_wallet_and_asset_paths_return_404(client, auth_headers):
    missing_wallet_relationships = client.get(
        "/api/v1/wallets/999/relationships",
        headers=auth_headers,
    )
    assert missing_wallet_relationships.status_code == 404
    assert missing_wallet_relationships.json()["detail"] == "Wallet not found"

    missing_wallet_flows = client.get(
        "/api/v1/wallets/999/flows",
        headers=auth_headers,
    )
    assert missing_wallet_flows.status_code == 404
    assert missing_wallet_flows.json()["detail"] == "Wallet not found"

    missing_asset_ticks = client.get(
        "/api/v1/markets/assets/999/ticks",
        headers=auth_headers,
    )
    assert missing_asset_ticks.status_code == 404
    assert missing_asset_ticks.json()["detail"] == "Asset not found"

    missing_asset_signals = client.get(
        "/api/v1/markets/assets/999/signals",
        headers=auth_headers,
    )
    assert missing_asset_signals.status_code == 404
    assert missing_asset_signals.json()["detail"] == "Asset not found"


def test_watchlist_payload_validation_is_strict(client, auth_headers):
    wallet_response = client.patch(
        "/api/v1/wallets/1/watchlist",
        headers=auth_headers,
        json={"watched": "false"},
    )
    assert wallet_response.status_code == 422

    asset_response = client.patch(
        "/api/v1/markets/assets/1/watchlist",
        headers=auth_headers,
        json={"watched": "true"},
    )
    assert asset_response.status_code == 422


def test_generate_alerts_deduplicates_similar_signals(db_session):
    first_signal = Signal(
        asset_id=1,
        wallet_id=1,
        signal_type="flow_imbalance_score",
        severity="high",
        status="new",
        title="Flow imbalance detected",
        description="First trigger",
        score=Decimal("72.0"),
        metric_value=Decimal("0.82"),
        details={"threshold": 0.6},
        observed_at=datetime.now(UTC),
    )
    second_signal = Signal(
        asset_id=1,
        wallet_id=1,
        signal_type="wallet_concentration_ratio",
        severity="high",
        status="new",
        title="Wallet concentration elevated",
        description="Second trigger",
        score=Decimal("76.0"),
        metric_value=Decimal("0.48"),
        details={"threshold": 0.35},
        observed_at=datetime.now(UTC),
    )
    db_session.add_all([first_signal, second_signal])
    db_session.flush()

    alerts = generate_alerts_for_signals(db_session, [first_signal, second_signal])

    assert len(alerts) == 2
    assert alerts[0].id == alerts[1].id
    assert alerts[0].details["repeated_trigger_count"] == 2
    assert alerts[0].details["merged_signal_count"] == 2
