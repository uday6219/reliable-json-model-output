"""Offline tests: no API key or network connection is required."""
import unittest
from types import SimpleNamespace

from generator import ModelOutputError, generate_task
from schemas import TaskItem


VALID = (
    '{"title":"Submit report","description":"Finish and submit the report",'
    '"priority":"high","due_date":"2026-12-30",'
    '"tags":["college","report"],"estimated_minutes":90}'
)


class FakeResponses:
    def __init__(self, outputs):
        self.outputs = iter(outputs)
        self.calls = 0

    def create(self, **kwargs):
        self.calls += 1
        return SimpleNamespace(output_text=next(self.outputs))


class FakeClient:
    def __init__(self, outputs):
        self.responses = FakeResponses(outputs)


class GeneratorTests(unittest.TestCase):
    def test_valid_json_returns_typed_object(self):
        client = FakeClient([VALID])
        result = generate_task(client, "Prepare my report")
        self.assertIsInstance(result, TaskItem)
        self.assertEqual(result.priority, "high")
        self.assertEqual(client.responses.calls, 1)

    def test_invalid_json_is_repaired(self):
        client = FakeClient(['{"title":', VALID])
        result = generate_task(client, "Prepare my report")
        self.assertIsInstance(result, TaskItem)
        self.assertEqual(client.responses.calls, 2)

    def test_wrong_type_is_rejected_then_repaired(self):
        bad = (
            '{"title":"Task","description":"Do it","priority":"urgent",'
            '"due_date":null,"tags":[],"estimated_minutes":"soon"}'
        )
        client = FakeClient([bad, VALID])
        result = generate_task(client, "Prepare my report")
        self.assertIsInstance(result, TaskItem)
        self.assertEqual(client.responses.calls, 2)

    def test_exhausted_retries_raise_instead_of_returning_bad_data(self):
        client = FakeClient(["not json", "still not json"])
        with self.assertRaises(ModelOutputError):
            generate_task(client, "Prepare my report", max_retries=1)
        self.assertEqual(client.responses.calls, 2)

    def test_extra_fields_are_rejected(self):
        bad = VALID[:-1] + ',"unexpected":"nope"}'
        client = FakeClient([bad, VALID])
        result = generate_task(client, "Prepare my report")
        self.assertIsInstance(result, TaskItem)
        self.assertEqual(client.responses.calls, 2)


if __name__ == "__main__":
    unittest.main()
