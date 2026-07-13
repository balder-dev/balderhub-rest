

try:
    import balderhub.crud
except ImportError as exc:
    raise RuntimeError(
        'you need to install this package with `crud` support '
        '(`pip install balderhub-rest[crud]` or `pip  install balderhub-rest[all]`)'
    ) from exc
