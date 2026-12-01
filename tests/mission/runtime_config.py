"""Readers for the runtime configuration files checked by the static INFRA tests."""


def read_repo_file(path: str) -> str:
    with open(path) as f:
        return f.read()


def read_dockerfile() -> str:
    return read_repo_file("Dockerfile")


def read_nginx_conf() -> str:
    return read_repo_file("docker/nginx.conf")


def read_supervisord_conf() -> str:
    return read_repo_file("docker/supervisord.conf")


def supervisord_program(name: str) -> str:
    section = read_supervisord_conf().split(f"[program:{name}]", 1)[1]
    return section.split("\n[", 1)[0]
