CREATE TABLE orders (
    id         TEXT PRIMARY KEY,
    dish       TEXT NOT NULL,
    boxes      INTEGER NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT boxes_limit CHECK (boxes BETWEEN 1 AND 10)
);
