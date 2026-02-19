"""External site connectors."""

from .base import JobConnector
from .linkedin_connector import LinkedInConnector

__all__ = ["JobConnector", "LinkedInConnector"]
