# Choose a publisher source connection

Select the contact source and fact source independently in **Connections → Plan your connection**. Use the recommendation for your actual database and installed driver.

| Source | Connection available today |
|---|---|
| PostgreSQL | Native ODBC with the PostgreSQL driver included in the publisher image. |
| SQL Server, Oracle | Native ODBC with the corresponding vendor driver supplied by the publisher. |
| IBM Db2, MySQL, MariaDB, Snowflake, other ODBC databases | Use mapped HTTPS or an HTTPS record-source service today. Native ODBC requires validation of the driver, generated queries and effective read-only privileges for that database. |
| HTTPS API | Use mapped HTTPS or the record-source service contract. |
| SQLite | Use only for local synthetic tests. Select an admitted source for a deployed Publisher Node. |

For PostgreSQL, Oracle or SQL Server, generate the dialect-specific source scaffolding with `oc connect init --dialect postgres|oracle|mssql --claims UtilityOccupancyV1 --out <new-directory>` (choose one dialect). Have the DBA create restricted views and a dedicated read-only account. Follow the generated binding and SQL, configure TLS and mount credentials from the publisher’s secret provider. Run `oc connect test --privileges <SourceBinding.json>` and `oc connect test --canaries <SourceBinding.json> <private-canaries.json>` from the node runtime.

For a vendor driver, follow the [driver mount instructions](DRIVER_MOUNT.md). Use the [mapped HTTPS source](HTTP_RECORD_SOURCE.md) or [Record Source Contract](RECORD_SOURCE_CONTRACT.md) for unsupported drivers.
