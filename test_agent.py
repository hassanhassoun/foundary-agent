import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from agent import perform_action, run_agent


def item(**values):
    result = SimpleNamespace(**values)
    result.model_dump = lambda **kwargs: values
    return result


class AgentTests(unittest.TestCase):
    def test_actions_and_safety_checks_are_returned_with_matching_call(self):
        page = Mock()
        page.screenshot.side_effect = [b"initial", b"after"]
        actions = [item(type="click", x=1, y=2, button="left"), item(type="type", text="hello")]
        check = item(id="check", code="warning", message="review")
        call = item(type="computer_call", call_id="call-1", actions=actions, pending_safety_checks=[check])
        first = item(id="response-1", status="completed", output=[call])
        last = item(status="completed", output=[], output_text="Done")
        client = Mock()
        client.responses.create.side_effect = [first, last]

        with patch("builtins.input", return_value="y"):
            self.assertEqual(run_agent(client, "deployment", page, "task", max_rounds=1), "Done")

        page.mouse.click.assert_called_once_with(1, 2, button="left")
        page.keyboard.insert_text.assert_called_once_with("hello")
        request = client.responses.create.call_args_list[1].kwargs
        self.assertEqual(request["previous_response_id"], "response-1")
        self.assertEqual(request["input"][0]["call_id"], "call-1")
        self.assertEqual(request["input"][0]["acknowledged_safety_checks"][0]["id"], "check")
        self.assertEqual(request["input"][0]["output"]["image_url"], "data:image/png;base64,YWZ0ZXI=")

    def test_decline_stops_before_executing_or_acknowledging(self):
        page = Mock()
        page.screenshot.return_value = b"initial"
        call = item(type="computer_call", call_id="call", actions=[item(type="click", x=1, y=2, button="left")],
                    pending_safety_checks=[])
        client = Mock()
        client.responses.create.return_value = item(status="completed", output=[call])
        with patch("builtins.input", return_value="n"), self.assertRaises(RuntimeError):
            run_agent(client, "deployment", page, "task")
        page.mouse.click.assert_not_called()
        self.assertEqual(client.responses.create.call_count, 1)

    def test_drag_releases_mouse_on_error(self):
        page = Mock()
        page.mouse.move.side_effect = [None, RuntimeError("failed")]
        action = item(type="drag", path=[item(x=1, y=2), item(x=3, y=4)])
        with self.assertRaises(RuntimeError):
            perform_action(page, action)
        page.mouse.up.assert_called_once()


if __name__ == "__main__":
    unittest.main()
