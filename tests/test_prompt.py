import asyncio

import pytest
from prompt_toolkit.output import DummyOutput

from questionary.prompt import PromptParameterException
from questionary.prompt import prompt
from questionary.prompt import prompt_async
from tests.utils import KeyInputs
from tests.utils import patched_prompt


def test_missing_message():
    with pytest.raises(PromptParameterException):
        prompt([{"type": "confirm", "name": "continue", "default": True}])


def test_missing_type():
    with pytest.raises(PromptParameterException):
        prompt(
            [
                {
                    "message": "Do you want to continue?",
                    "name": "continue",
                    "default": True,
                }
            ]
        )


def test_missing_name():
    with pytest.raises(PromptParameterException):
        prompt(
            [
                {
                    "type": "confirm",
                    "message": "Do you want to continue?",
                    "default": True,
                }
            ]
        )


@pytest.mark.parametrize(
    "question,shared,answer_name",
    [
        ({"name": "local"}, {"name": "shared", "type": "confirm"}, "local"),
        ({"type": "confirm"}, {"name": "shared", "type": "text"}, "shared"),
    ],
)
def test_shared_type_and_name_defaults(question, shared, answer_name):
    question = {"message": "Continue?", **question}
    result = patched_prompt([question], "y" + KeyInputs.ENTER, **shared)
    assert result == {answer_name: True}


def test_shared_print_type_does_not_require_name():
    assert patched_prompt({"message": "Hello"}, "", type="print") == {}


def test_shared_when_skips_question_before_evaluating_choices():
    def unexpected_choices(answers):
        pytest.fail("choices should not be evaluated for a skipped question")

    question = {"type": "select", "name": "colour", "message": "Pick a colour"}
    result = patched_prompt(
        question, "", when=lambda answers: False, choices=unexpected_choices
    )
    assert result == {}


def test_shared_callable_choices_and_default():
    question = {"type": "select", "name": "colour", "message": "Pick a colour"}
    result = patched_prompt(
        question,
        KeyInputs.ENTER,
        answers={"previous": "blue"},
        choices=lambda answers: ["red", answers["previous"]],
        default=lambda answers: answers["previous"],
    )
    assert result == {"previous": "blue", "colour": "blue"}


def test_async_prompt_uses_shared_type_and_name():
    question = {"message": "Hello"}
    result = asyncio.run(
        prompt_async(question, type="print", name="hello", output=DummyOutput())
    )
    assert result == {"hello": None}


def test_invalid_question_type():
    with pytest.raises(ValueError):
        prompt(
            [
                {
                    "type": "mytype",
                    "message": "Do you want to continue?",
                    "name": "continue",
                    "default": True,
                }
            ]
        )


def test_missing_print_message():
    """Test 'print' raises exception if missing 'message'"""
    with pytest.raises(PromptParameterException):
        prompt(
            [
                {
                    "name": "test",
                    "type": "print",
                }
            ]
        )


def test_print_no_name():
    """'print' type doesn't require a name so it
    should not throw PromptParameterException"""
    questions = [{"type": "print", "message": "Hello World"}]
    result = patched_prompt(questions, "")
    assert result == {}


def test_print_with_name():
    """'print' type should return {name: None} when name is provided"""
    questions = [{"name": "hello", "type": "print", "message": "Hello World"}]
    result = patched_prompt(questions, "")
    assert result == {"hello": None}
