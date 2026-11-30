from li_source.base import Source
from li_source.dma import DmaSource
from li_source.dummy import DummySource
from li_source.manual import ManualSource

SOURCES = {"dummy": DummySource, "dma": DmaSource, "manual": ManualSource}


def get_source(name: str) -> Source:
    return SOURCES[name]()


__all__ = ["DmaSource", "DummySource", "ManualSource", "SOURCES", "Source", "get_source"]
