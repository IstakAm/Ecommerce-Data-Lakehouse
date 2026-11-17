-- migrate:up

ALTER TABLE Orders
ADD COLUMN status VARCHAR(20) NOT NULL DEFAULT 'pending'
CHECK (status IN ('pending','delivered', 'cancelled'));

-- migrate:down

ALTER TABLE Orders
DROP COLUMN status;
