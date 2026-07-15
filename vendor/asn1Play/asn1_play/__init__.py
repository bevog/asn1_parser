"""asn1Play package bootstrap.

Upstream ships an empty ``__init__.py``; local standalone needs these exports
so imports such as ``from asn1_play import PACKAGE_NAME`` succeed.
"""

from asn1_play._tool_name import (
    TOOL_NAME,
    TOOL_TITLE,
    TOOL_SW_MODULE_NAME,
    TOOL_SW_PACKAGE_NAME,
    TOOL_TEST_PACKAGE_NAME,
)
from asn1_play._version import __version__

PACKAGE_NAME = "asn1_play"
__all__ = [
    "PACKAGE_NAME",
    "TOOL_NAME",
    "TOOL_TITLE",
    "TOOL_SW_MODULE_NAME",
    "TOOL_SW_PACKAGE_NAME",
    "TOOL_TEST_PACKAGE_NAME",
    "__version__",
]
