from typing import Any

from sqlalchemy import inspect, text
from sqlalchemy.exc import SQLAlchemyError

from app.core.database import engine


MAX_ROWS = 100

# Only tables explicitly approved for agent access.
ALLOWED_TABLES = {
    "investigations"
}


class PostgreSQLConnector:
    """Controlled, read-only PostgreSQL data connector."""

    def health_check(self) -> dict[str, Any]:
        try:
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))

            return {
                "connected": True,
                "database": "postgresql"
            }

        except SQLAlchemyError:
            return {
                "connected": False,
                "database": "postgresql"
            }

    def list_tables(self) -> list[str]:
        inspector = inspect(engine)

        return sorted(
            table
            for table in inspector.get_table_names()
            if table in ALLOWED_TABLES
        )

    def get_table_columns(self, table_name: str) -> list[dict]:
        self._validate_table(table_name)

        inspector = inspect(engine)

        return [
            {
                "name": column["name"],
                "type": str(column["type"]),
                "nullable": column["nullable"]
            }
            for column in inspector.get_columns(table_name)
        ]

    def read_records(
        self,
        table_name: str,
        limit: int = 20
    ) -> list[dict[str, Any]]:

        self._validate_table(table_name)

        if not isinstance(limit, int) or isinstance(limit, bool):
            raise ValueError("Limit must be an integer")

        if not 1 <= limit <= MAX_ROWS:
            raise ValueError(
                f"Limit must be between 1 and {MAX_ROWS}"
            )

        # Table names cannot be SQL parameters.
        # They are safe here because they are checked against
        # the explicit allowlist above.
        query = text(
            f'SELECT * FROM "{table_name}" LIMIT :limit'
        )

        try:
            with engine.connect() as connection:
                result = connection.execute(
                    query,
                    {"limit": limit}
                )

                return [
                    dict(row)
                    for row in result.mappings().all()
                ]

        except SQLAlchemyError as exc:
            raise RuntimeError(
                "Database read operation failed"
            ) from exc

    @staticmethod
    def _validate_table(table_name: str) -> None:
        if table_name not in ALLOWED_TABLES:
            raise ValueError(
                f"Access to table '{table_name}' is not permitted"
            )


postgres_connector = PostgreSQLConnector()
