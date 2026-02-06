from app.services.check_service import CheckService


def test_prize_rule_first_prize(db_session):
    service = CheckService(db_session)
    result = service._check(
        ticket_red="01,08,14,22,26,31",
        ticket_blue="09",
        draw_red="01,08,14,22,26,31",
        draw_blue="09",
    )
    assert result["level"] == "一等奖"
    assert result["prize"] == 5000000


def test_prize_rule_no_hit(db_session):
    service = CheckService(db_session)
    result = service._check(
        ticket_red="01,02,03,04,05,06",
        ticket_blue="01",
        draw_red="11,12,13,14,15,16",
        draw_blue="09",
    )
    assert result["level"] == "未中奖"
    assert result["prize"] == 0
