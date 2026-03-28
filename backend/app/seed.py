from datetime import UTC, datetime, timedelta
from decimal import Decimal

from sqlalchemy import select

from app.core.security import get_password_hash
from app.db.session import SessionLocal
from app.models import Alert, Asset, AuditLog, Investigation, MarketTick, Note, Role, Signal, User, Wallet, WalletFlow
from app.services.alert_service import generate_alerts_for_signals
from app.services.analytics_service import generate_signals


def seed_demo_data() -> None:
    db = SessionLocal()
    try:
        analyst_role = db.scalar(select(Role).where(Role.name == "analyst"))
        if analyst_role is None:
            analyst_role = Role(name="analyst", description="Default surveillance analyst role.")
            db.add(analyst_role)
            db.flush()

        user = db.scalar(select(User).where(User.email == "analyst@example.com"))
        if user is None:
            user = User(
                email="analyst@example.com",
                full_name="Demo Analyst",
                password_hash=get_password_hash("DemoPassword123!"),
                status="active",
                role_id=analyst_role.id,
            )
            db.add(user)
            db.flush()
        else:
            user.password_hash = get_password_hash("DemoPassword123!")
            user.role_id = analyst_role.id

        existing_asset = db.scalar(select(Asset.id).limit(1))
        if existing_asset is not None:
            db.commit()
            return

        btc = Asset(symbol="BTC", name="Bitcoin", asset_type="coin", network="Bitcoin", is_active=True)
        eth = Asset(symbol="ETH", name="Ethereum", asset_type="coin", network="Ethereum", is_active=True)
        sol = Asset(symbol="SOL", name="Solana", asset_type="coin", network="Solana", is_active=True)
        usdt = Asset(symbol="USDT", name="Tether", asset_type="stablecoin", network="Ethereum", is_active=True)
        db.add_all([btc, eth, sol, usdt])
        db.flush()

        recorded_at = datetime.now(UTC)
        market_points = [
            (timedelta(hours=0), Decimal("64000.00"), Decimal("18000000000.00")),
            (timedelta(hours=4), Decimal("64210.00"), Decimal("18400000000.00")),
            (timedelta(hours=8), Decimal("64650.00"), Decimal("19000000000.00")),
            (timedelta(hours=12), Decimal("65225.00"), Decimal("20500000000.00")),
            (timedelta(hours=16), Decimal("65975.00"), Decimal("21500000000.00")),
            (timedelta(hours=20), Decimal("67250.00"), Decimal("24800000000.00")),
            (timedelta(hours=24), Decimal("68125.42"), Decimal("31000000000.00")),
        ]
        eth_points = [
            (timedelta(hours=0), Decimal("3180.00"), Decimal("7200000000.00")),
            (timedelta(hours=4), Decimal("3205.00"), Decimal("7400000000.00")),
            (timedelta(hours=8), Decimal("3245.00"), Decimal("7600000000.00")),
            (timedelta(hours=12), Decimal("3302.00"), Decimal("8200000000.00")),
            (timedelta(hours=16), Decimal("3360.00"), Decimal("9100000000.00")),
            (timedelta(hours=20), Decimal("3448.00"), Decimal("11600000000.00")),
            (timedelta(hours=24), Decimal("3520.11"), Decimal("14200000000.00")),
        ]
        sol_points = [
            (timedelta(hours=0), Decimal("138.00"), Decimal("2900000000.00")),
            (timedelta(hours=4), Decimal("141.25"), Decimal("3100000000.00")),
            (timedelta(hours=8), Decimal("143.10"), Decimal("3300000000.00")),
            (timedelta(hours=12), Decimal("147.80"), Decimal("3800000000.00")),
            (timedelta(hours=16), Decimal("152.20"), Decimal("4100000000.00")),
            (timedelta(hours=20), Decimal("158.40"), Decimal("5200000000.00")),
            (timedelta(hours=24), Decimal("166.90"), Decimal("7600000000.00")),
        ]
        usdt_points = [
            (timedelta(hours=0), Decimal("1.00"), Decimal("48000000000.00")),
            (timedelta(hours=4), Decimal("1.00"), Decimal("49200000000.00")),
            (timedelta(hours=8), Decimal("1.00"), Decimal("50100000000.00")),
            (timedelta(hours=12), Decimal("1.00"), Decimal("51000000000.00")),
            (timedelta(hours=16), Decimal("1.00"), Decimal("53000000000.00")),
            (timedelta(hours=20), Decimal("1.00"), Decimal("54500000000.00")),
            (timedelta(hours=24), Decimal("1.00"), Decimal("55800000000.00")),
        ]
        db.add_all(
            [
                *[
                    MarketTick(
                        asset_id=btc.id,
                        price_usd=price,
                        volume_24h_usd=volume,
                        market_cap_usd=Decimal("1340000000000.00"),
                        recorded_at=recorded_at - timedelta(hours=24) + offset,
                    )
                    for offset, price, volume in market_points
                ],
                *[
                    MarketTick(
                        asset_id=eth.id,
                        price_usd=price,
                        volume_24h_usd=volume,
                        market_cap_usd=Decimal("423000000000.00"),
                        recorded_at=recorded_at - timedelta(hours=24) + offset,
                    )
                    for offset, price, volume in eth_points
                ],
                *[
                    MarketTick(
                        asset_id=sol.id,
                        price_usd=price,
                        volume_24h_usd=volume,
                        market_cap_usd=Decimal("78000000000.00"),
                        recorded_at=recorded_at - timedelta(hours=24) + offset,
                    )
                    for offset, price, volume in sol_points
                ],
                *[
                    MarketTick(
                        asset_id=usdt.id,
                        price_usd=price,
                        volume_24h_usd=volume,
                        market_cap_usd=Decimal("104000000000.00"),
                        recorded_at=recorded_at - timedelta(hours=24) + offset,
                    )
                    for offset, price, volume in usdt_points
                ],
            ]
        )

        wallet = Wallet(
            label="Observed Exchange Wallet",
            address="0xd8da6bf26964af9d7eed9e03e53415d37aa96045",
            wallet_type="exchange",
            risk_level="high",
            monitored=True,
            jurisdiction="US",
            description="Seed wallet for MVP read-only flows and Ethereum transfer ingestion checks.",
            primary_asset_id=eth.id,
        )
        db.add(wallet)
        db.flush()

        peer_wallet = Wallet(
            label="Peer Market Maker Wallet",
            address="0xde0b295669a9fd93d5f28d9ec85e40f4cb697bae",
            wallet_type="market_maker",
            risk_level="medium",
            monitored=True,
            jurisdiction="EU",
            description="Peer wallet to provide baseline volume for concentration, imbalance, and live transfer ingestion.",
            primary_asset_id=eth.id,
        )
        db.add(peer_wallet)
        db.flush()

        treasury_wallet = Wallet(
            label="OTC Treasury Wallet",
            address="0x742d35cc6634c0532925a3b844bc454e4438f44e",
            wallet_type="treasury",
            risk_level="medium",
            monitored=True,
            jurisdiction="SG",
            description="Treasury wallet used to demo monitored treasury flows, stablecoin movements, and investigation summary context.",
            primary_asset_id=usdt.id,
        )
        db.add(treasury_wallet)
        db.flush()

        suspect_wallet = Wallet(
            label="High-Risk Counterparty Wallet",
            address="0x13f4ea83d0bd40e75c8222255bc855a974568dd4",
            wallet_type="counterparty",
            risk_level="critical",
            monitored=False,
            jurisdiction="Unknown",
            description="Seeded high-risk counterparty to support alert evidence and cluster hints in the wallet workflow.",
            primary_asset_id=eth.id,
        )
        db.add(suspect_wallet)
        db.flush()

        wallet_flows = [
            WalletFlow(
                wallet_id=wallet.id,
                asset_id=eth.id,
                direction="in",
                amount=Decimal("120.00000000"),
                tx_hash="0xseedwalletflow001",
                counterparty_address=suspect_wallet.address,
                occurred_at=recorded_at - timedelta(days=3),
            ),
            WalletFlow(
                wallet_id=wallet.id,
                asset_id=eth.id,
                direction="out",
                amount=Decimal("80.00000000"),
                tx_hash="0xseedwalletflow002",
                counterparty_address="0xaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
                occurred_at=recorded_at - timedelta(days=2, hours=8),
            ),
            WalletFlow(
                wallet_id=wallet.id,
                asset_id=eth.id,
                direction="in",
                amount=Decimal("650.25000000"),
                tx_hash="0xseedwalletflow003",
                counterparty_address=peer_wallet.address,
                occurred_at=recorded_at - timedelta(hours=18),
            ),
            WalletFlow(
                wallet_id=wallet.id,
                asset_id=eth.id,
                direction="in",
                amount=Decimal("600.25000000"),
                tx_hash="0xseedwalletflow004",
                counterparty_address=treasury_wallet.address,
                occurred_at=recorded_at - timedelta(hours=8),
            ),
            WalletFlow(
                wallet_id=wallet.id,
                asset_id=eth.id,
                direction="out",
                amount=Decimal("725.25000000"),
                tx_hash="0xseedwalletflow008",
                counterparty_address=suspect_wallet.address,
                occurred_at=recorded_at - timedelta(hours=2),
            ),
            WalletFlow(
                wallet_id=peer_wallet.id,
                asset_id=eth.id,
                direction="in",
                amount=Decimal("150.00000000"),
                tx_hash="0xseedwalletflow005",
                counterparty_address="0xdddddddddddddddddddddddddddddddddddddddd",
                occurred_at=recorded_at - timedelta(days=3, hours=4),
            ),
            WalletFlow(
                wallet_id=peer_wallet.id,
                asset_id=eth.id,
                direction="out",
                amount=Decimal("160.00000000"),
                tx_hash="0xseedwalletflow006",
                counterparty_address="0xeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee",
                occurred_at=recorded_at - timedelta(days=2, hours=6),
            ),
            WalletFlow(
                wallet_id=peer_wallet.id,
                asset_id=eth.id,
                direction="in",
                amount=Decimal("170.00000000"),
                tx_hash="0xseedwalletflow007",
                counterparty_address="0xffffffffffffffffffffffffffffffffffffffff",
                occurred_at=recorded_at - timedelta(days=1, hours=6),
            ),
            WalletFlow(
                wallet_id=peer_wallet.id,
                asset_id=eth.id,
                direction="out",
                amount=Decimal("410.00000000"),
                tx_hash="0xseedwalletflow009",
                counterparty_address=wallet.address,
                occurred_at=recorded_at - timedelta(hours=7),
            ),
            WalletFlow(
                wallet_id=treasury_wallet.id,
                asset_id=usdt.id,
                direction="in",
                amount=Decimal("2500000.00000000"),
                tx_hash="0xseedwalletflow010",
                counterparty_address=wallet.address,
                occurred_at=recorded_at - timedelta(days=1, hours=8),
            ),
            WalletFlow(
                wallet_id=treasury_wallet.id,
                asset_id=usdt.id,
                direction="out",
                amount=Decimal("2100000.00000000"),
                tx_hash="0xseedwalletflow011",
                counterparty_address=suspect_wallet.address,
                occurred_at=recorded_at - timedelta(hours=5),
            ),
            WalletFlow(
                wallet_id=treasury_wallet.id,
                asset_id=usdt.id,
                direction="out",
                amount=Decimal("950000.00000000"),
                tx_hash="0xseedwalletflow012",
                counterparty_address=peer_wallet.address,
                occurred_at=recorded_at - timedelta(hours=2, minutes=30),
            ),
        ]
        db.add_all(wallet_flows)
        db.flush()

        generated_signals = generate_signals(db)
        generated_alerts = generate_alerts_for_signals(db, generated_signals)
        db.flush()

        manual_signals = [
            Signal(
                asset_id=btc.id,
                wallet_id=None,
                signal_type="abnormal_volume_score",
                severity="high",
                status="new",
                title="BTC spot volume surged against baseline",
                description="Seeded market surveillance signal to keep the market view presentation-rich on first launch.",
                score=Decimal("74.5000"),
                metric_value=Decimal("3.1000"),
                details={"threshold": 2.0, "scenario": "market_breakout"},
                observed_at=recorded_at - timedelta(minutes=40),
            ),
            Signal(
                asset_id=usdt.id,
                wallet_id=treasury_wallet.id,
                signal_type="wallet_concentration_ratio",
                severity="high",
                status="new",
                title="Treasury stablecoin concentration elevated",
                description="Seeded concentration signal for treasury watchlist presentation.",
                score=Decimal("71.2000"),
                metric_value=Decimal("0.4700"),
                details={"threshold": 0.35, "scenario": "treasury_concentration"},
                observed_at=recorded_at - timedelta(minutes=28),
            ),
            Signal(
                asset_id=eth.id,
                wallet_id=wallet.id,
                signal_type="burst_transfer_anomaly_score",
                severity="critical",
                status="new",
                title="Observed exchange wallet burst transfer anomaly",
                description="Seeded burst transfer signal for a high-priority demo case.",
                score=Decimal("88.4000"),
                metric_value=Decimal("2.9100"),
                details={"threshold": 2.0, "scenario": "burst_cluster"},
                observed_at=recorded_at - timedelta(minutes=10),
            ),
        ]
        db.add_all(manual_signals)
        db.flush()

        generated_signals.extend(manual_signals)
        generated_alerts.extend(generate_alerts_for_signals(db, manual_signals))
        db.flush()

        distinct_alerts = list({alert.id: alert for alert in generated_alerts}.values())
        distinct_alerts.sort(key=lambda item: (item.trigger_score or Decimal("0")), reverse=True)

        lead_alert = distinct_alerts[0] if distinct_alerts else None
        secondary_alert = distinct_alerts[1] if len(distinct_alerts) > 1 else lead_alert

        investigations: list[Investigation] = []
        if lead_alert is not None:
            lead_investigation = Investigation(
                alert_id=lead_alert.id,
                owner_user_id=user.id,
                title="High-priority exchange wallet burst review",
                status="under_review",
                priority="high",
                opened_at=recorded_at - timedelta(minutes=12),
            )
            db.add(lead_investigation)
            investigations.append(lead_investigation)
        if secondary_alert is not None and secondary_alert.id != (lead_alert.id if lead_alert is not None else None):
            secondary_investigation = Investigation(
                alert_id=secondary_alert.id,
                owner_user_id=user.id,
                title="Treasury concentration follow-up",
                status="new",
                priority="medium",
                opened_at=recorded_at - timedelta(minutes=20),
            )
            db.add(secondary_investigation)
            investigations.append(secondary_investigation)
        db.flush()

        if investigations:
            seeded_notes = [
                Note(
                    investigation_id=investigations[0].id,
                    alert_id=investigations[0].alert_id,
                    user_id=user.id,
                    body="Seeded analyst note: outbound burst aligns with repeated high-risk counterparties and should be reviewed first in a demo.",
                ),
                Note(
                    investigation_id=investigations[0].id,
                    alert_id=investigations[0].alert_id,
                    user_id=user.id,
                    body="Initial disposition: keep the case under review until wallet relationship checks are complete.",
                ),
            ]
            if len(investigations) > 1:
                seeded_notes.append(
                    Note(
                        investigation_id=investigations[1].id,
                        alert_id=investigations[1].alert_id,
                        user_id=user.id,
                        body="Treasury concentration appears operationally plausible, but repeated stablecoin routing should still be documented.",
                    )
                )
            db.add_all(seeded_notes)

        db.add(
            AuditLog(
                entity_type="signal_generation",
                entity_id=str(generated_signals[0].id) if generated_signals else "seed",
                action="analytics_seed_created",
                actor_user_id=user.id,
                details={
                    "source": "seed_demo_data",
                    "generated_signal_count": len(generated_signals),
                    "generated_alert_count": len(distinct_alerts),
                    "tracked_asset_count": 4,
                    "tracked_wallet_count": 4,
                },
            )
        )

        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    seed_demo_data()
