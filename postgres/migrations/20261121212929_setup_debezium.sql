
-- migrate:up

CREATE ROLE debezium WITH LOGIN REPLICATION;

GRANT CONNECT ON DATABASE lakehouse TO debezium;
GRANT USAGE ON SCHEMA public TO debezium;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO debezium;

ALTER DEFAULT PRIVILEGES IN SCHEMA public
GRANT SELECT ON TABLES TO debezium;

CREATE PUBLICATION dbz_publication
FOR TABLE
    users,
    brands,
    categories,
    products,
    orders,
    order_items;


-- migrate:down

DROP PUBLICATION IF EXISTS dbz_publication;

ALTER DEFAULT PRIVILEGES IN SCHEMA public
REVOKE SELECT ON TABLES FROM debezium;

REVOKE ALL PRIVILEGES ON ALL TABLES IN SCHEMA public FROM debezium;
REVOKE USAGE ON SCHEMA public FROM debezium;
REVOKE CONNECT ON DATABASE lakehouse FROM debezium;

DROP ROLE IF EXISTS debezium;

