class IngestionError(Exception):
    """Base ingestion exception."""


class IngestionConfigurationError(IngestionError):
    """Raised when a provider is enabled without the required configuration."""


class IngestionProviderError(IngestionError):
    """Raised when a provider request or response cannot be used safely."""
