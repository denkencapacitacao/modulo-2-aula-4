CREATE TABLE IF NOT EXISTS raw_events (
  id BIGSERIAL PRIMARY KEY,
  source_file TEXT NOT NULL,
  payload JSONB NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_raw_events_created_at ON raw_events (created_at DESC);
CREATE INDEX IF NOT EXISTS idx_raw_events_payload_gin ON raw_events USING GIN (payload);
