from app.main import event

def test_event_is_sse_json():
    line = event("RUN_STARTED", runId="abc")
    assert line.startswith("data: ")
    assert '"type": "RUN_STARTED"' in line
    assert '"runId": "abc"' in line
    assert line.endswith("\n\n")
