from app.services.vehicle_safety_guard import check_safety

def test_brake_is_critical():
    result = check_safety("My brake is failing")
    assert result["critical"] is True

def test_normal_question_is_not_critical():
    result = check_safety("What is the service interval?")
    assert result["critical"] is False
