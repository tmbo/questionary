import asyncio
import platform
import sys

import pytest
from prompt_toolkit.output import DummyOutput
from pytest import fail

from questionary import text
from questionary import utils
from questionary.question import Question
from questionary.utils import is_prompt_toolkit_3
from tests.utils import KeyInputs
from tests.utils import execute_with_input_pipe


def test_ask_should_catch_keyboard_exception():
    def run(inp):
        inp.send_text(KeyInputs.CONTROLC)
        question = text("Hello?", input=inp, output=DummyOutput())
        try:
            result = question.ask()
            assert result is None
        except KeyboardInterrupt:
            fail("Keyboard Interrupt should be caught by `ask()`")

    execute_with_input_pipe(run)


def test_skipping_of_questions():
    def run(inp):
        question = text("Hello?", input=inp, output=DummyOutput()).skip_if(
            condition=True, default=42
        )
        response = question.ask()
        assert response == 42

    execute_with_input_pipe(run)


def test_skipping_of_questions_unsafe():
    def run(inp):
        question = text("Hello?", input=inp, output=DummyOutput()).skip_if(
            condition=True, default=42
        )
        response = question.unsafe_ask()
        assert response == 42

    execute_with_input_pipe(run)


def test_skipping_of_skipping_of_questions():
    def run(inp):
        inp.send_text("World" + KeyInputs.ENTER + "\r")
        question = text("Hello?", input=inp, output=DummyOutput()).skip_if(
            condition=False, default=42
        )
        response = question.ask()
        assert response == "World" and not response == 42

    execute_with_input_pipe(run)


def test_skipping_of_skipping_of_questions_unsafe():
    def run(inp):
        inp.send_text("World" + KeyInputs.ENTER + "\r")
        question = text("Hello?", input=inp, output=DummyOutput()).skip_if(
            condition=False, default=42
        )
        response = question.unsafe_ask()
        assert response == "World" and not response == 42

    execute_with_input_pipe(run)


@pytest.mark.skipif(
    not is_prompt_toolkit_3() and platform.system() == "Windows",
    reason="requires prompt_toolkit >= 3",
)
def test_async_ask_question():
    loop = asyncio.new_event_loop()

    def run(inp):
        inp.send_text("World" + KeyInputs.ENTER + "\r")
        question = text("Hello?", input=inp, output=DummyOutput())
        response = loop.run_until_complete(question.ask_async())
        assert response == "World"

    execute_with_input_pipe(run)


def test_multiline_text():
    def run(inp):
        inp.send_text(f"Hello{KeyInputs.ENTER}world{KeyInputs.ESCAPE}{KeyInputs.ENTER}")
        question = text("Hello?", input=inp, output=DummyOutput(), multiline=True)
        response = question.ask()
        assert response == "Hello\nworld"

    execute_with_input_pipe(run)


@pytest.mark.skipif(not is_prompt_toolkit_3(), reason="requires prompt_toolkit >= 3")
@pytest.mark.parametrize("ptk3", [False, True])
@pytest.mark.parametrize("patch_stdout", [False, True])
@pytest.mark.parametrize("raises", [False, True])
def test_async_stdout_patch_lifetime(monkeypatch, ptk3, patch_stdout, raises):
    from prompt_toolkit.application import create_app_session
    from prompt_toolkit.patch_stdout import StdoutProxy

    original_stdout = sys.stdout
    active_during_prompt = []

    async def run_prompt():
        active_during_prompt.append(isinstance(sys.stdout, StdoutProxy))
        await asyncio.sleep(0)
        active_during_prompt.append(isinstance(sys.stdout, StdoutProxy))
        if raises:
            raise ValueError("prompt failed")
        return "answer"

    class LegacyFuture:
        def to_asyncio_future(self):
            return run_prompt()

    class Application:
        def run_async(self):
            return run_prompt() if ptk3 else LegacyFuture()

    monkeypatch.setattr(utils, "ACTIVATED_ASYNC_MODE", True)
    monkeypatch.setattr(utils, "is_prompt_toolkit_3", lambda: ptk3)
    question = Question(Application())
    with create_app_session(output=DummyOutput()):
        if raises:
            with pytest.raises(ValueError, match="prompt failed"):
                asyncio.run(question.unsafe_ask_async(patch_stdout=patch_stdout))
        else:
            assert (
                asyncio.run(question.unsafe_ask_async(patch_stdout=patch_stdout))
                == "answer"
            )

    assert active_during_prompt == [patch_stdout, patch_stdout]
    assert sys.stdout is original_stdout
