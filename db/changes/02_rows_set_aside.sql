-- Change 2, 29 December 2026. Needed by app/load.py (build step 5).

-- ---------- 1. Rows that could not go in ----------
-- Why: the design says "put that row aside for a person", but we had only a number, not the row itself.
CREATE TABLE set_aside (
    aside_id      bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    load_id       bigint NOT NULL REFERENCES loads,
    table_name    text NOT NULL,
    line_no       int  NOT NULL,                              -- the line in the bank's file
    row_key       text NOT NULL,                              -- its number, to see when a good copy arrives
    loan_id       text,                                       -- no REFERENCES: the loan may be the unknown part
    bank_row      jsonb NOT NULL,                             -- exactly what the bank sent
    why           text NOT NULL CHECK (btrim(why) <> ''),
    fixed_by_load bigint REFERENCES loads                     -- empty = still open
);
CREATE INDEX ON set_aside (loan_id) WHERE fixed_by_load IS NULL;
ALTER TABLE set_aside ENABLE ROW LEVEL SECURITY;
ALTER TABLE set_aside FORCE ROW LEVEL SECURITY;
CREATE POLICY job ON set_aside TO loan_job USING (true) WITH CHECK (true);
CREATE POLICY see ON set_aside FOR SELECT TO loan_app USING ((SELECT my_role()) IN ('credit_risk', 'audit'));   -- they see all loans already
GRANT SELECT ON set_aside TO loan_app;
GRANT SELECT, INSERT ON set_aside TO loan_job;
GRANT UPDATE (fixed_by_load) ON set_aside TO loan_job;        -- the bank's row itself can never be changed
CREATE TRIGGER keep_history AFTER UPDATE OR DELETE ON set_aside FOR EACH ROW EXECUTE FUNCTION write_history();

-- ---------- 2. A refused file may have no readable day ----------
ALTER TABLE loads ALTER COLUMN data_day DROP NOT NULL;
ALTER TABLE loads ADD CONSTRAINT loaded_needs_day CHECK (result = 'refused' OR data_day IS NOT NULL);
