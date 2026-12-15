# SPDX-FileCopyrightText: 2020 CERN.
# SPDX-FileCopyrightText: 2026 Graz University of Technology.
# SPDX-License-Identifier: MIT

"""Test the localization of EDTF string."""

import pytest
from marshmallow import Schema, ValidationError

from marshmallow_utils.fields import (
    EDTFDateString,
    EDTFDateTimeString,
    EDTFLevel2DateString,
)


class SchemaDateTest(Schema):
    date = EDTFDateString()


class SchemaDateTimeTest(Schema):
    datetime = EDTFDateTimeString()


class SchemaLVL2DateTest(Schema):
    date = EDTFLevel2DateString()


def test_dump_date():
    assert SchemaDateTest().dump({"date": "2020-09/2020-10"}) == {
        "date": "2020-09/2020-10",
    }


def test_dump_lvl2_date():
    assert SchemaDateTest().dump({"date": "2020-09-XX/2020-10-XX"}) == {
        "date": "2020-09-XX/2020-10-XX",
    }


def test_dump_datetime():
    assert SchemaDateTimeTest().dump({"datetime": "2020-01-01T10:00:00"}) == {
        "datetime": "2020-01-01T10:00:00",
    }


def test_load_date():
    s = SchemaDateTest()
    assert s.load({"date": "2020-09/2020-10"})
    assert s.load({"date": "2020-01-01"})
    # Invalid
    pytest.raises(ValidationError, s.load, {"date": "2020-09-21garbage"})
    # Not chronological
    pytest.raises(ValidationError, s.load, {"date": "2021/2020"})
    # Interval not supported
    pytest.raises(ValidationError, s.load, {"date": "2020-01-01T10:00:00"})


def test_load_lvl2date():
    s = SchemaLVL2DateTest()
    assert s.load({"date": "2020?"})
    assert s.load({"date": "2020-01-01"})
    assert s.load({"date": "2004-06-~01/2004-06-~20"})
    assert s.load({"date": "2020-01-XX"})


def test_load_datetime():
    s = SchemaDateTimeTest()
    assert s.load({"datetime": "2020-01-01T10:00:00"})
    # Invalid interval
    pytest.raises(
        ValidationError, s.load, {"datetime": "2020-01-01T10:00:00/2020-02-01T10:00:00"}
    )
