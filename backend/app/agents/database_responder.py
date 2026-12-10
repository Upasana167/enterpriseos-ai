from app.orchestration.state import EnterpriseState


def database_responder_agent(state: EnterpriseState) -> dict:
    """Format database results and report their actual execution status."""

    tool_results = state.get("tool_results", {})
    tool_calls = state.get("tool_calls", [])
    errors = state.get("errors", [])

    status = "Completed"

    if errors:
        status = "Failed"

    if not tool_results:
        status = "Failed"

    for call in tool_calls:
        if call.get("status") != "success":
            status = "Failed"

    lines = [
        "# Database Query Result",
        ""
    ]

    if not tool_results:
        lines.append("No database results were returned.")
        lines.append("")

    for tool_name, result in tool_results.items():

        lines.extend([
            f"## Operation: {tool_name.replace('_', ' ').title()}",
            ""
        ])

        if tool_name == "database_health":
            connected = (
                isinstance(result, dict)
                and result.get("connected") is True
            )

            database = (
                result.get("database", "Unknown")
                if isinstance(result, dict)
                else "Unknown"
            )

            if not connected:
                status = "Failed"

            lines.extend([
                f"- Connection status: {'Connected' if connected else 'Not connected'}",
                f"- Database: {database}",
                ""
            ])

        elif tool_name == "list_database_tables":
            if isinstance(result, list):
                lines.append(f"- Tables found: {len(result)}")

                for table in result:
                    lines.append(f"- {table}")
            else:
                status = "Failed"
                lines.append("Unexpected result format.")

            lines.append("")

        elif tool_name == "inspect_database_table":
            if isinstance(result, list):
                lines.append(f"- Columns found: {len(result)}")
                lines.append("")
                lines.append("| Column | Data Type | Nullable |")
                lines.append("|---|---|---|")

                for column in result:
                    if not isinstance(column, dict):
                        status = "Failed"
                        continue

                    lines.append(
                        f"| {column.get('name', 'Unknown')} "
                        f"| {column.get('type', 'Unknown')} "
                        f"| {column.get('nullable', 'Unknown')} |"
                    )
            else:
                status = "Failed"
                lines.append("Unexpected result format.")

            lines.append("")

        elif tool_name == "read_database_records":
            if isinstance(result, list):
                lines.append(f"- Records returned: {len(result)}")
                lines.append("")

                if result:
                    columns = list(result[0].keys())

                    lines.append(
                        "| " + " | ".join(columns) + " |"
                    )
                    lines.append(
                        "| " + " | ".join(["---"] * len(columns)) + " |"
                    )

                    for record in result:
                        values = [
                            str(record.get(column, ""))
                            .replace("|", "\\|")
                            .replace("\n", " ")
                            for column in columns
                        ]

                        lines.append(
                            "| " + " | ".join(values) + " |"
                        )
                else:
                    lines.append("No records were found.")
            else:
                status = "Failed"
                lines.append("Unexpected result format.")

            lines.append("")

        else:
            status = "Failed"
            lines.append("No formatter is available for this operation.")
            lines.append("")

    lines.extend([
        "## Execution Details",
        ""
    ])

    for call in tool_calls:
        lines.append(f"- Tool executed: {call.get('tool', 'Unknown')}")
        lines.append(f"- Arguments: {call.get('arguments', {})}")
        lines.append(f"- Execution status: {call.get('status', 'Unknown')}")

    if errors:
        lines.extend([
            "",
            "## Errors",
            ""
        ])
        lines.extend(f"- {error}" for error in errors)

    lines.extend([
        "",
        f"Status: {status}"
    ])

    return {
        "report": "\n".join(lines)
    }
