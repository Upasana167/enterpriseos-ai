from typing import Any, Callable

from app.tools.postgres_connector import postgres_connector


class ToolRegistry:
    """Central registry for approved enterprise tools."""

    def __init__(self):
        self._tools: dict[str, Callable] = {
            "database_health": self._database_health,
            "list_database_tables": self._list_database_tables,
            "inspect_database_table": self._inspect_database_table,
            "read_database_records": self._read_database_records,
        }

    def list_tools(self) -> list[dict[str, str]]:
        return [
            {
                "name": name,
                "description": description
            }
            for name, description in [
                (
                    "database_health",
                    "Check PostgreSQL connectivity"
                ),
                (
                    "list_database_tables",
                    "List permitted database tables"
                ),
                (
                    "inspect_database_table",
                    "Inspect columns of an approved table"
                ),
                (
                    "read_database_records",
                    "Read records from an approved table"
                ),
            ]
        ]
    
    def get_tool_definitions(self) -> list[dict[str, Any]]:
        """Return structured definitions for LLM-based tool selection."""

        return [
            {
                "name": "database_health",
                "description": "Check PostgreSQL database connectivity.",
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            },
            {
                "name": "list_database_tables",
                "description": "List database tables approved for agent access.",
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            },
            {
                "name": "inspect_database_table",
                "description": "Inspect columns of an approved database table.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "table_name": {
                            "type": "string",
                            "enum": ["investigations"]
                        }
                    },
                    "required": ["table_name"]
                }
            },
            {
                "name": "read_database_records",
                "description": "Read records from an approved database table. Maximum 100 records.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "table_name": {
                            "type": "string",
                            "enum": ["investigations"]
                        },
                        "limit": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 100,
                            "default": 20
                        }
                    },
                    "required": ["table_name"]
                }
            }
        ]


    def execute(
        self,
        tool_name: str,
        arguments: dict[str, Any] | None = None
    ) -> Any:

        if not isinstance(arguments, dict) and arguments is not None:
            raise ValueError("Tool arguments must be a dictionary")

        arguments = arguments or {}

        tool = self._tools.get(tool_name)

        if tool is None:
            raise ValueError(
                f"Tool '{tool_name}' is not registered"
            )

        return tool(arguments)

    @staticmethod
    def _validate_arguments(
        arguments: dict[str, Any],
        allowed: set[str]
    ) -> None:

        unexpected = set(arguments) - allowed

        if unexpected:
            raise ValueError(
                f"Unexpected arguments: {sorted(unexpected)}"
            )

    def _database_health(self, arguments: dict) -> dict:
        self._validate_arguments(arguments, set())
        return postgres_connector.health_check()

    def _list_database_tables(self, arguments: dict) -> list[str]:
        self._validate_arguments(arguments, set())
        return postgres_connector.list_tables()

    def _inspect_database_table(self, arguments: dict) -> list[dict]:
        self._validate_arguments(arguments, {"table_name"})

        table_name = arguments.get("table_name")

        if not isinstance(table_name, str) or not table_name:
            raise ValueError("A valid table_name is required")

        return postgres_connector.get_table_columns(table_name)

    def _read_database_records(self, arguments: dict) -> list[dict]:
        self._validate_arguments(
            arguments,
            {"table_name", "limit"}
        )

        table_name = arguments.get("table_name")
        limit = arguments.get("limit", 20)

        if not isinstance(table_name, str) or not table_name:
            raise ValueError("A valid table_name is required")

        return postgres_connector.read_records(
            table_name=table_name,
            limit=limit
        )


tool_registry = ToolRegistry()
