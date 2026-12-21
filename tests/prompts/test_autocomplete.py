# -*- coding: utf-8 -*-

import json

import pytest

from tests.utils import KeyInputs
from tests.utils import feed_cli_with_input


def test_autocomplete():
    message = "Pick your poison "
    text = "python3\r"
    kwargs = {
        "choices": ["python3", "python2"],
    }
    result, cli = feed_cli_with_input("autocomplete", message, text, **kwargs)
    assert result == "python3"


def test_no_choices_autocomplete():
    message = "Pick your poison "
    text = "python2\r"

    with pytest.raises(ValueError):
        feed_cli_with_input("autocomplete", message, text, choices=[])


def test_validate_autocomplete():
    message = "Pick your poison"
    text = "python123\r"

    kwargs = {
        "choices": ["python3", "python2", "python123"],
    }
    result, cli = feed_cli_with_input(
        "autocomplete",
        message,
        text,
        validate=lambda x: "c++" not in x or "?",
        **kwargs,
    )
    assert result == "python123"


def test_use_tab_autocomplete():
    message = "Pick your poison"
    texts = ["p", KeyInputs.TAB + KeyInputs.TAB + KeyInputs.ENTER + "\r"]
    kwargs = {
        "choices": ["python3", "python2", "python123"],
    }
    result, cli = feed_cli_with_input("autocomplete", message, texts, **kwargs)
    assert result == "python2"


def test_use_key_tab_autocomplete():
    message = "Pick your poison"
    texts = [
        "p",
        KeyInputs.TAB + KeyInputs.TAB + KeyInputs.TAB + KeyInputs.ENTER + "\r",
    ]
    kwargs = {
        "choices": ["python3", "python2", "python123", "c++"],
    }
    result, cli = feed_cli_with_input("autocomplete", message, texts, **kwargs)
    assert result == "python123"


def test_ignore_case_autocomplete():
    message = ("Pick your poison",)
    kwargs = {
        "choices": ["python3", "python2"],
    }
    texts = ["P", KeyInputs.TAB + KeyInputs.TAB + KeyInputs.ENTER + "\r"]
    result, cli = feed_cli_with_input(
        "autocomplete", message, texts, **kwargs, ignore_case=False
    )
    assert result == "P"

    texts = ["p", KeyInputs.TAB + KeyInputs.TAB + KeyInputs.ENTER + "\r"]

    result, cli = feed_cli_with_input(
        "autocomplete", message, texts, **kwargs, ignore_case=True
    )
    assert result == "python2"


def test_match_middle_autocomplete():
    message = ("Pick your poison",)
    kwargs = {
        "choices": ["python3", "python2"],
    }
    texts = ["t", KeyInputs.TAB + KeyInputs.TAB + KeyInputs.ENTER + "\r"]
    result, cli = feed_cli_with_input(
        "autocomplete", message, texts, **kwargs, match_middle=False
    )
    assert result == "t"

    result, cli = feed_cli_with_input(
        "autocomplete", message, texts, **kwargs, match_middle=True
    )
    assert result == "python2"


def test_autocomplete_does_not_mutate_meta_information():
    import questionary
    from prompt_toolkit.completion import CompleteEvent
    from prompt_toolkit.document import Document
    from prompt_toolkit.formatted_text.utils import fragment_list_to_text
    from prompt_toolkit.input import create_pipe_input
    from prompt_toolkit.output import DummyOutput

    metadata = {"pear": "Fruit"}
    labels = []
    with create_pipe_input() as pipe:
        for _ in range(2):
            prompt = questionary.autocomplete(
                "Choose a fruit",
                choices=["pear"],
                meta_information=metadata,
                input=pipe,
                output=DummyOutput(),
            )
            completer = prompt.application.current_buffer.completer
            (choice,) = completer.get_completions(
                Document("pe"), CompleteEvent()
            )
            labels.append(fragment_list_to_text(choice.display_meta))

    assert labels == ["Fruit", "Fruit"]
    assert metadata == {"pear": "Fruit"}
    assert json.dumps(metadata) == '{"pear": "Fruit"}'
