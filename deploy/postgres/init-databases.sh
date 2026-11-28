
#!/bin/bash
set -e

psql \
    -v ON_ERROR_STOP=1 \
    --username "$POSTGRES_USER" \
    --dbname "$POSTGRES_DB" \
    -v db_user="$POSTGRES_USER" <<'EOSQL'

SELECT format(
    'CREATE DATABASE %I OWNER %I',
    dbname,
    :'db_user'
)
FROM (
    VALUES
        ('hotel_auth_db'),
        ('hotel_catalog_db'),
        ('hotel_availability_db'),
        ('hotel_booking_db'),
        ('hotel_payment_db'),
        ('hotel_notification_db')
) AS databases(dbname)
WHERE NOT EXISTS (
    SELECT 1
    FROM pg_database
    WHERE datname = databases.dbname
)
\gexec

EOSQL

echo "All hotel booking databases are ready."
