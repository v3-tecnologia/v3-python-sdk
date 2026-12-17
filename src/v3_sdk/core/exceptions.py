class V3Error(Exception):
    pass


class ConfigurationError(V3Error, ValueError):
    pass
