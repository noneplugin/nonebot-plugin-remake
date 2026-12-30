"""Regression for #21: conflicting talent picks must retry, not accept."""

import itertools
import re
import unittest


def select_talents_once(resp: str, talents: list):
    """Mirror the fixed select_talents branch for a single response."""

    def conflict_talents(selected):
        for t1, t2 in itertools.combinations(selected, 2):
            if t1.exclusive_with(t2):
                return t1, t2
        return None

    messages = []
    if matched := re.fullmatch(r"\s*(\d)\s*(\d)\s*(\d)\s*", resp):
        nums = sorted(int(n) for n in matched.groups())
        if nums[-1] >= 10:
            messages.append("请发送正确的编号")
            return None, messages, "continue"
        selected = [talents[n] for n in nums]
        if conflict := conflict_talents(selected):
            messages.append(
                f"你选择的天赋“{conflict[0].name}”和“{conflict[1].name}”不能同时拥有，请重新选择"
            )
            return None, messages, "continue"
        return selected, messages, "return"
    return None, messages, "other"


class Talent:
    def __init__(self, id, name, exclusive):
        self.id = id
        self.name = name
        self.exclusive = exclusive

    def exclusive_with(self, other):
        return other.id in self.exclusive or self.id in other.exclusive


class TestTalentSelectionFlow(unittest.TestCase):
    def setUp(self):
        self.talents = [
            Talent(0, "A", exclusive={1}),
            Talent(1, "B", exclusive={0}),
            Talent(2, "C", exclusive=set()),
            Talent(3, "D", exclusive=set()),
            Talent(4, "E", exclusive=set()),
            Talent(5, "F", exclusive=set()),
            Talent(6, "G", exclusive=set()),
            Talent(7, "H", exclusive=set()),
            Talent(8, "I", exclusive=set()),
            Talent(9, "J", exclusive=set()),
        ]

    def test_conflict_retries_instead_of_accepting(self):
        selected, messages, action = select_talents_once("0 1 2", self.talents)
        self.assertIsNone(selected)
        self.assertEqual(action, "continue")
        self.assertTrue(any("不能同时拥有" in m for m in messages))

    def test_valid_selection_returns(self):
        selected, messages, action = select_talents_once("2 3 4", self.talents)
        self.assertEqual(action, "return")
        self.assertEqual([t.name for t in selected], ["C", "D", "E"])


if __name__ == "__main__":
    unittest.main()
