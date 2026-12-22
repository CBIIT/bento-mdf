"""Tests for converting MDF specifications to bento-meta entities."""

import pytest
from bento_meta.objects import Property, Term

from bento_mdf.mdf.convert import entity_to_spec, spec_to_entity


def test_null_term_value_reports_offending_spec():
    spec = {
        "Value": None,
        "Origin": "caDSR",
        "Definition": "None",
        "Code": "TBD",
    }

    with pytest.raises(ValueError) as exc_info:
        spec_to_entity(
            None,
            spec,
            {"_commit": "dummy"},
            Term,
        )

    message = str(exc_info.value)
    assert "Term Value cannot be null" in message
    assert repr(spec) in message

def test_term_with_value_generates_handle():
    term = spec_to_entity(
        None,
        {
            "Value": "Adjacent Biospecimen",
            "Origin": "caDSR",
        },
        {"_commit": "dummy"},
        Term,
    )

    assert term.value == "Adjacent Biospecimen"
    assert term.handle == "adjacent_biospecimen"


def test_property_range_round_trip():
    prop = spec_to_entity(
        "age",
        {
            "Type": "integer",
            "Range": {
                "min": 0,
                "max": 120,
            },
        },
        {
            "model": "TEST",
            "_commit": "dummy",
        },
        Property,
    )

    assert prop.minimum == 0
    assert prop.maximum == 120
    assert prop.exclusive_minimum is None
    assert prop.exclusive_maximum is None
    assert prop.range == {
        "min": 0,
        "max": 120,
    }

    output = entity_to_spec(prop)

    assert output["Type"] == "integer"
    assert output["Range"] == {
        "min": 0,
        "max": 120,
    }


def test_property_without_range_does_not_write_empty_range():
    prop = spec_to_entity(
        "age",
        {"Type": "integer"},
        {
            "model": "TEST",
            "_commit": "dummy",
        },
        Property,
    )

    output = entity_to_spec(prop)

    assert "Range" not in output


def test_range_is_rejected_for_non_numerical_property():
    with pytest.raises(
        ValueError,
        match="Range is only valid for numerical property 'name'",
    ):
        spec_to_entity(
            "name",
            {
                "Type": "string",
                "Range": {
                    "min": 1,
                },
            },
            {
                "model": "TEST",
                "_commit": "dummy",
            },
            Property,
        )