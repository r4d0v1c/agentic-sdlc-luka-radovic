def pytest_configure(config):
    config.addinivalue_line(
        "markers",
        "contract: needs a running docker compose stack (excluded by default)",
    )
