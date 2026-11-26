from pathlib import Path
import pytest

from cyclefloat.settings import SAMPLE_NAME
from cyclefloat.trip_maturity.contracts import Windows
from cyclefloat.dock_events.service import inspect_feed
from cyclefloat.process import prepare_batch


@pytest.fixture(scope='session')
def source_bytes() -> bytes:
    root = Path(__file__).resolve().parent.parent
    return (root/'sample_data'/SAMPLE_NAME).read_bytes()


@pytest.fixture(scope='session')
def source(source_bytes):
    return inspect_feed(source_bytes)


@pytest.fixture(scope='session')
def prepared(source_bytes):
    return prepare_batch(source_bytes,Windows())
