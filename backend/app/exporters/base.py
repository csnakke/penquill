"""Abstract base class for report exporters."""
import uuid
from abc import ABC, abstractmethod

from sqlalchemy.orm import Session


class ExporterBase(ABC):
    """Abstract base for report exporters (DOCX, PDF, etc.)."""

    def __init__(self, template):
        self.template = template

    @abstractmethod
    def render(self, project_id: uuid.UUID, db: Session) -> bytes:
        """
        Render the report for the given project and return raw bytes.

        Args:
            project_id: UUID of the project to export
            db: Active SQLAlchemy session

        Returns:
            Raw bytes of the generated report file
        """
        ...
