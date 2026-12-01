"""Turn on pytest-mpl's image comparison (--mpl) by default, but only when the plugin is active.

With pytest-mpl (the dev group), plain `pytest` compares images against tests/baseline/. Without
it (not installed, or `-p no:pytest_mpl`), `pytest` runs every other test and skips the image
tests instead of running them unchecked. --mpl-generate-path=... (regenerate baselines) is
unaffected.
"""

import pytest


def _mpl_active(config) -> bool:
    return config.pluginmanager.hasplugin("pytest_mpl") and hasattr(config.option, "mpl")


@pytest.hookimpl(tryfirst=True)
def pytest_configure(config):
    if _mpl_active(config):
        config.option.mpl = True
    else:
        config.addinivalue_line("markers", "mpl_image_compare: image test (needs pytest-mpl)")


def pytest_collection_modifyitems(config, items):
    if _mpl_active(config):
        return
    skip = pytest.mark.skip(reason="pytest-mpl is not active")
    for item in items:
        if item.get_closest_marker("mpl_image_compare"):
            item.add_marker(skip)
