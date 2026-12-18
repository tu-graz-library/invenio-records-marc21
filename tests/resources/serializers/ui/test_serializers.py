# SPDX-FileCopyrightText: 2021-2026 Graz University of Technology.
# SPDX-License-Identifier: MIT

"""Tests for Resources UI marc21 serializer."""

from collections.abc import Callable
from json import load
from pathlib import Path
from typing import Any

import decorator
import pytest
from flask import Flask

from invenio_records_marc21.resources.serializers.ui import Marc21UIJSONSerializer
from invenio_records_marc21.resources.serializers.ui.schema import Marc21UISchema


def test_ui_json_serializer_init() -> None:
    """Test ui json serializer."""
    marc = Marc21UIJSONSerializer()
    assert isinstance(marc.object_schema, Marc21UISchema)


def load_as_json(func: Callable) -> Any:  # noqa: ANN401
    """Decorate to load content of file as dictionary from a json file."""

    def wrapper(*args: dict, **__: dict) -> Any:  # noqa: ANN401
        parent = Path(__file__).parent
        with Path(f"{parent}/../data/{args[2]}.json").open() as fp:
            test = load(fp)
        with Path(f"{parent}/../data/{args[3]}.json").open() as fp:
            expected = load(fp)
        return func(args[1], test, expected)

    return decorator.decorator(wrapper, func)


@pytest.mark.parametrize(
    ("test_record", "expected_ui"),
    [
        ("primer_test", "primer_expected_ui"),
        ("publ_ebook_test", "publ_ebook_expected_ui"),
        ("publ_university_test", "publ_university_expected_ui"),
        ("map_test", "map_expected_ui"),
        ("abstract_test", "abstract_expected_ui"),
        ("abstract_duplicate_test", "abstract_duplicate_expected_ui"),
        ("abstract_language_test", "abstract_language_expected_ui"),
        ("isbn_test", "isbn_expected_ui"),
        ("record_w_issues_test", "record_w_issues_expected_ui"),
        ("youtube_test", "youtube_expected_ui"),
    ],
)
@load_as_json
def test_ui_json_serializer_dump_obj(
    app: Flask,
    test_record: dict,
    expected_ui: dict,
) -> None:
    """Test ui json serializer."""
    with app.app_context():
        marc = Marc21UIJSONSerializer()
        obj = marc.dump_obj(test_record)

        assert isinstance(obj["ui"], dict)
        assert isinstance(obj["metadata"], dict)
        assert sorted(expected_ui["metadata"]) == sorted(obj["metadata"])
        assert test_record["pids"]["doi"]["identifier"] == obj["ui"]["links"]["doi"]


def test_ui_json_serializer_dump_list(app: Flask, list_records: dict) -> None:
    """Test ui json serializer."""
    with app.app_context():
        marc = Marc21UIJSONSerializer()
        obj_list = marc.dump_list(list_records)

        for record, obj in zip(
            obj_list["hits"]["hits"],
            list_records["hits"]["hits"],
            strict=True,
        ):
            assert "metadata" in obj
            assert record["metadata"] == obj["metadata"]
