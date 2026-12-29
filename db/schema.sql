-- Build step 3: the tables, and the rules that make the DATABASE refuse mistakes.
-- Made by db/setup.py. V1 to V11 are the "must never happen" rules in fde/01_problem_definition.md.
-- Money is always whole rupees.

-- ========== 1. The database users ==========
-- The boss (superuser) only makes the tables. Passwords are set by db/setup.py, never here.
DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'loan_app') THEN CREATE ROLE loan_app LOGIN; END IF;   -- the screen and the AI helper
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'loan_job') THEN CREATE ROLE loan_job LOGIN; END IF;   -- the nightly load and the money rules
END $$;

-- ========== 2. People ==========
CREATE TABLE staff (
    staff_id text PRIMARY KEY,
    name     text NOT NULL,
    role     text NOT NULL CHECK (role IN ('manager', 'credit_risk', 'operations', 'collections', 'fraud', 'audit')),
    active   boolean NOT NULL DEFAULT true          -- false = left the bank, sees nothing
);
CREATE TABLE borrowers (
    borrower_id   text PRIMARY KEY,
    business_name text NOT NULL, owner_name text NOT NULL, trade text NOT NULL,
    started_on    date, address text, phone text
);
CREATE TABLE sellers (
    account_no  text PRIMARY KEY,                   -- V7: a seller is known by the account. Two sellers may have the same name
    seller_name text NOT NULL, owner_name text,
    started_on  date, address text, phone text
);

-- ========== 3. Facts from the bank ==========
CREATE TABLE loans (
    loan_id         text PRIMARY KEY,
    borrower_id     text NOT NULL REFERENCES borrowers,       -- REFERENCES: this borrower must exist
    loan_type       text NOT NULL CHECK (loan_type IN ('term', 'daily')),
    approved_amount bigint NOT NULL CHECK (approved_amount > 0),
    approved_on     date NOT NULL,
    branch          text NOT NULL,
    manager_id      text NOT NULL REFERENCES staff,           -- every loan has one owner
    times_renewed   int NOT NULL DEFAULT 0 CHECK (times_renewed >= 0)
);
CREATE TABLE promises (
    loan_id       text NOT NULL REFERENCES loans,
    item_no       int  NOT NULL CHECK (item_no > 0),
    item          text NOT NULL,
    quantity      int  NOT NULL CHECK (quantity > 0),
    agreed_amount bigint NOT NULL CHECK (agreed_amount > 0),
    seller_name   text,                                       -- as written on the paper
    expected_by   date,
    incomplete    boolean GENERATED ALWAYS AS (seller_name IS NULL OR expected_by IS NULL) STORED,   -- marks itself; nobody can hide it
    PRIMARY KEY (loan_id, item_no)
);
CREATE TABLE payments (
    payment_id    text PRIMARY KEY,                           -- V1: the same payment cannot come in twice
    loan_id       text NOT NULL REFERENCES loans,
    paid_on       date NOT NULL,
    direction     text NOT NULL CHECK (direction IN ('out', 'in')),
    amount        bigint NOT NULL CHECK (amount > 0),
    party_name    text,
    party_account text,                                       -- may be an unknown account. That is a fact we want to keep
    bank_note     text
);
CREATE TABLE proofs (
    proof_id       text PRIMARY KEY,
    loan_id        text NOT NULL REFERENCES loans,
    kind           text NOT NULL CHECK (kind IN ('bill', 'delivery note', 'photo', 'visit')),
    proof_date     date NOT NULL,
    given_by       text NOT NULL CHECK (given_by IN ('seller', 'borrower', 'bank visitor', 'outside checker')),
    seller_name    text,
    item           text NOT NULL,
    quantity       int CHECK (quantity >= 0),                 -- 0 is allowed: a visitor may find nothing
    amount         bigint CHECK (amount > 0),
    serial_numbers text[] NOT NULL DEFAULT '{}',              -- [] = a list
    what_was_seen  text,
    confirmed_by   text REFERENCES staff                      -- the person who checked what the AI read
);
CREATE TABLE messages (
    message_id  bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    loan_id     text NOT NULL REFERENCES loans,
    sent_on     date NOT NULL,
    from_whom   text NOT NULL,
    text        text NOT NULL,
    accepted    boolean,                                      -- empty = not decided yet
    accepted_by text REFERENCES staff
);
CREATE TABLE confirmations (
    loan_id text NOT NULL REFERENCES loans, contacted_on date NOT NULL,
    result  text NOT NULL CHECK (result IN ('knows the loan', 'does not know the loan', 'no answer')),
    PRIMARY KEY (loan_id, contacted_on)
);
CREATE TABLE repayments (
    loan_id     text NOT NULL REFERENCES loans, due_on date NOT NULL,
    amount_due  bigint NOT NULL CHECK (amount_due > 0),
    paid_on     date,
    amount_paid bigint NOT NULL DEFAULT 0 CHECK (amount_paid >= 0),
    PRIMARY KEY (loan_id, due_on),
    CHECK (amount_paid = 0 OR paid_on IS NOT NULL)            -- money came, so there must be a day
);
CREATE TABLE monthly_figures (
    loan_id text NOT NULL REFERENCES loans,
    month   date NOT NULL CHECK (extract(day FROM month) = 1),   -- always the first day of the month
    sales_this_year bigint, sales_last_year bigint, stock_reported bigint,
    PRIMARY KEY (loan_id, month)
);
CREATE TABLE usual_prices (
    item text PRIMARY KEY, low_price bigint NOT NULL, high_price bigint NOT NULL,
    CHECK (low_price > 0 AND high_price >= low_price)
);
CREATE TABLE loads (
    load_id     bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    file_name   text NOT NULL,
    fingerprint text NOT NULL,                                -- checksum of the file
    data_day    date NOT NULL,
    loaded_at   timestamptz NOT NULL DEFAULT now(),
    rows_expected int NOT NULL, rows_loaded int NOT NULL, rows_aside int NOT NULL DEFAULT 0,
    result      text NOT NULL CHECK (result IN ('loaded', 'refused')),
    why         text,
    CHECK (result = 'refused' OR rows_loaded + rows_aside = rows_expected),   -- no row may disappear
    CHECK (result = 'loaded' OR why IS NOT NULL)
);
CREATE UNIQUE INDEX same_file_once ON loads (fingerprint) WHERE result = 'loaded';

-- ========== 4. What our tool works out ==========
CREATE TABLE results (
    loan_id       text NOT NULL REFERENCES loans,
    item_no       int  NOT NULL DEFAULT 0,                    -- 0 = the whole loan
    day           date NOT NULL,
    rule_version  text NOT NULL,
    paid          bigint NOT NULL CHECK (paid >= 0),          -- after money that came back
    explained     bigint NOT NULL CHECK (explained >= 0),
    not_explained bigint NOT NULL CHECK (not_explained >= 0),
    waiting       bigint NOT NULL CHECK (waiting >= 0),
    cannot_see    bigint NOT NULL CHECK (cannot_see >= 0),
    reason        text NOT NULL CHECK (btrim(reason) <> ''),
    papers        text[] NOT NULL,                            -- payment and proof numbers
    PRIMARY KEY (loan_id, item_no, day, rule_version),
    CONSTRAINT parts_add_up CHECK (explained + not_explained + waiting + cannot_see = paid),   -- V2
    CONSTRAINT needs_papers CHECK (paid = 0 OR cardinality(papers) > 0)                         -- V3
);
CREATE TABLE follow_ups (
    follow_up_id  bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    loan_id       text NOT NULL REFERENCES loans,
    item_no       int,
    question      text NOT NULL CHECK (btrim(question) <> ''),
    amount        bigint CHECK (amount >= 0),
    owner_id      text NOT NULL REFERENCES staff,             -- one owner
    due_on        date NOT NULL,                              -- one date
    state         text NOT NULL DEFAULT 'new' CHECK (state IN ('new', 'asked', 'answered', 'watching', 'higher', 'closed')),
    reason        text,
    decision      text CHECK (decision IN ('explained', 'change accepted', 'money returned', 'moved to help', 'not recovered')),   -- V4: no word for "fraud"
    decided_by    text REFERENCES staff,
    checked_by    text REFERENCES staff,
    created_at    timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT watching_needs_reason CHECK (state <> 'watching' OR btrim(coalesce(reason, '')) <> ''),
    CONSTRAINT closing_needs_two_people CHECK (state <> 'closed' OR (                            -- V10
        decision IS NOT NULL AND btrim(coalesce(reason, '')) <> '' AND decided_by IS NOT NULL AND checked_by IS NOT NULL
        AND checked_by <> decided_by AND checked_by <> owner_id))
);
CREATE TABLE private_cases (                                  -- V11: only the fraud team and audit can read this
    case_id   bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    loan_id   text NOT NULL REFERENCES loans,
    why       text NOT NULL CHECK (btrim(why) <> ''),
    papers    text[] NOT NULL CHECK (cardinality(papers) > 0),
    opened_by text NOT NULL REFERENCES staff,
    opened_at timestamptz NOT NULL DEFAULT now(),
    decision  text
);
CREATE TABLE documents (                                      -- policy and letters in small parts, for document search
    document_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name text NOT NULL, version text NOT NULL, page int NOT NULL, part int NOT NULL DEFAULT 1,
    loan_id text REFERENCES loans,                            -- empty = bank policy, for all staff
    text text NOT NULL,
    UNIQUE (name, version, page, part)
);
CREATE TABLE history (
    history_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    at         timestamptz NOT NULL DEFAULT clock_timestamp(),
    who        text NOT NULL,                                 -- the person, or the program
    db_user    text NOT NULL,
    table_name text NOT NULL,
    action     text NOT NULL,
    loan_id    text,
    old_values jsonb, new_values jsonb                        -- V9: before and after
);
CREATE INDEX ON payments (loan_id); CREATE INDEX ON proofs (loan_id); CREATE INDEX ON loans (manager_id);
CREATE INDEX ON follow_ups (loan_id); CREATE INDEX ON follow_ups (owner_id, due_on); CREATE INDEX ON history (loan_id);

-- ========== 5. Who is asking? ==========
-- The app says once for each request who is signed in:  SELECT set_config('app.user_id', 'OF40', true);
CREATE FUNCTION me() RETURNS text LANGUAGE sql STABLE SECURITY DEFINER SET search_path = public, pg_temp AS
$$ SELECT staff_id FROM staff WHERE staff_id = current_setting('app.user_id', true) AND active AND session_user <> 'loan_job' $$;   -- a program is never a person
CREATE FUNCTION my_role() RETURNS text LANGUAGE sql STABLE SECURITY DEFINER SET search_path = public, pg_temp AS
$$ SELECT role FROM staff WHERE staff_id = me() $$;

-- ========== 6. History writes itself ==========
CREATE FUNCTION write_history() RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER SET search_path = public, pg_temp AS $$
DECLARE before jsonb; after jsonb;
BEGIN
    IF TG_OP <> 'INSERT' THEN before := to_jsonb(OLD); END IF;
    IF TG_OP <> 'DELETE' THEN after := to_jsonb(NEW); END IF;
    INSERT INTO history (who, db_user, table_name, action, loan_id, old_values, new_values)
    VALUES (coalesce(me(), session_user), session_user, TG_TABLE_NAME, TG_OP, coalesce(after, before) ->> 'loan_id', before, after);
    RETURN NULL;
END $$;
DO $$ DECLARE t text; BEGIN
    -- what people do: every step. What the bank sends: only changes, because new rows are already counted in "loads"
    FOREACH t IN ARRAY ARRAY['staff', 'follow_ups', 'private_cases', 'messages', 'documents'] LOOP
        EXECUTE format('CREATE TRIGGER keep_history AFTER INSERT OR UPDATE OR DELETE ON %I FOR EACH ROW EXECUTE FUNCTION write_history()', t);
    END LOOP;
    FOREACH t IN ARRAY ARRAY['borrowers', 'sellers', 'loans', 'promises', 'payments', 'proofs', 'confirmations', 'repayments', 'monthly_figures', 'usual_prices', 'results', 'loads'] LOOP
        EXECUTE format('CREATE TRIGGER keep_history AFTER UPDATE OR DELETE ON %I FOR EACH ROW EXECUTE FUNCTION write_history()', t);
    END LOOP;
END $$;
CREATE FUNCTION refuse_change() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION '% can only be added to', TG_TABLE_NAME; END $$;
CREATE TRIGGER add_only BEFORE UPDATE OR DELETE OR TRUNCATE ON history  FOR EACH STATEMENT EXECUTE FUNCTION refuse_change();
CREATE TRIGGER add_only BEFORE UPDATE OR DELETE OR TRUNCATE ON payments FOR EACH STATEMENT EXECUTE FUNCTION refuse_change();   -- V1: a payment is never edited or lost

-- ========== 7. The life of a question ==========
CREATE FUNCTION follow_up_guard() RETURNS trigger LANGUAGE plpgsql SET search_path = public, pg_temp AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        IF NEW.state <> 'new' OR NEW.decision IS NOT NULL OR NEW.decided_by IS NOT NULL OR NEW.checked_by IS NOT NULL THEN
            RAISE EXCEPTION 'a question must start as new, without a decision'; END IF;
        RETURN NEW;
    END IF;
    IF NEW.loan_id <> OLD.loan_id THEN RAISE EXCEPTION 'a question cannot move to another loan'; END IF;
    IF NEW.state = OLD.state AND OLD.state = 'closed' THEN RAISE EXCEPTION 'a closed question must be opened again first'; END IF;
    IF NEW.state <> OLD.state THEN
        IF OLD.state || ' to ' || NEW.state NOT IN ('new to asked', 'new to higher', 'asked to answered', 'asked to higher', 'answered to closed',
            'answered to watching', 'answered to higher', 'watching to new', 'higher to closed', 'closed to new') THEN
            RAISE EXCEPTION 'this move is not allowed: % to %', OLD.state, NEW.state; END IF;
        IF NEW.state = 'higher' AND session_user <> 'loan_job' THEN RAISE EXCEPTION 'only the clock moves a question higher'; END IF;
        IF NEW.state IN ('closed', 'watching') AND me() IS NULL THEN RAISE EXCEPTION 'only a person may do this'; END IF;
        IF NEW.state = 'new' THEN NEW.decision := NULL; NEW.decided_by := NULL; NEW.checked_by := NULL; RETURN NEW; END IF;   -- old decision stays in history
    END IF;
    IF NEW.decision IS DISTINCT FROM OLD.decision THEN
        IF NEW.decided_by IS DISTINCT FROM me() THEN RAISE EXCEPTION 'sign a decision with your own name'; END IF;
        IF OLD.checked_by IS NOT NULL THEN RAISE EXCEPTION 'this decision was already checked'; END IF;
    END IF;
    IF NEW.decided_by IS DISTINCT FROM OLD.decided_by AND NEW.decided_by IS DISTINCT FROM me() THEN RAISE EXCEPTION 'sign a decision with your own name'; END IF;
    IF NEW.checked_by IS DISTINCT FROM OLD.checked_by AND NEW.checked_by IS DISTINCT FROM me() THEN RAISE EXCEPTION 'sign a check with your own name'; END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER guard BEFORE INSERT OR UPDATE ON follow_ups FOR EACH ROW EXECUTE FUNCTION follow_up_guard();

-- ========== 8. What each database user may do ==========
REVOKE ALL ON ALL TABLES IN SCHEMA public FROM PUBLIC;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO loan_app;
GRANT INSERT, UPDATE ON follow_ups TO loan_app;
GRANT INSERT ON messages, private_cases TO loan_app;
-- The app gets no DELETE at all, and cannot write into history by itself.
GRANT SELECT, INSERT ON borrowers, sellers, loans, promises, payments, proofs, messages, confirmations, repayments, monthly_figures, usual_prices, loads, results, follow_ups, documents TO loan_job;
GRANT UPDATE ON borrowers, sellers, loans, promises, proofs, repayments, monthly_figures, usual_prices, follow_ups TO loan_job;
GRANT SELECT ON staff TO loan_job;

-- ========== 9. Row locks: which rows a person sees (V8) ==========
DO $$ DECLARE t text; BEGIN
    FOR t IN SELECT tablename FROM pg_tables WHERE schemaname = 'public' LOOP
        EXECUTE format('ALTER TABLE %I ENABLE ROW LEVEL SECURITY', t);     -- from now on: no policy = no rows
        EXECUTE format('ALTER TABLE %I FORCE ROW LEVEL SECURITY', t);
        IF t NOT IN ('private_cases', 'history') THEN EXECUTE format('CREATE POLICY job ON %I TO loan_job USING (true) WITH CHECK (true)', t); END IF;
    END LOOP;
END $$;
-- Loans: the main lock. All other loan tables follow it.
CREATE POLICY see ON loans FOR SELECT TO loan_app USING (
       ((SELECT my_role()) = 'manager' AND manager_id = (SELECT me()))
    OR (SELECT my_role()) IN ('credit_risk', 'audit')
    OR ((SELECT my_role()) = 'fraud' AND loan_id IN (SELECT loan_id FROM private_cases)));
DO $$ DECLARE t text; BEGIN
    FOREACH t IN ARRAY ARRAY['promises', 'payments', 'proofs', 'messages', 'confirmations', 'repayments', 'monthly_figures', 'results', 'follow_ups'] LOOP
        EXECUTE format('CREATE POLICY see ON %I FOR SELECT TO loan_app USING (loan_id IN (SELECT loan_id FROM loans))', t);
    END LOOP;
    FOREACH t IN ARRAY ARRAY['staff', 'sellers', 'usual_prices', 'loads'] LOOP
        EXECUTE format('CREATE POLICY see ON %I FOR SELECT TO loan_app USING ((SELECT my_role()) IN (''manager'', ''credit_risk'', ''audit'', ''fraud''))', t);
    END LOOP;
END $$;
CREATE POLICY see ON borrowers FOR SELECT TO loan_app USING (borrower_id IN (SELECT borrower_id FROM loans));
CREATE POLICY see ON documents FOR SELECT TO loan_app USING ((SELECT me()) IS NOT NULL AND (loan_id IS NULL OR loan_id IN (SELECT loan_id FROM loans)));
CREATE POLICY see ON private_cases FOR SELECT TO loan_app USING ((SELECT my_role()) IN ('fraud', 'audit'));
CREATE POLICY see ON history FOR SELECT TO loan_app USING (
       (SELECT my_role()) = 'audit'
    OR (loan_id IN (SELECT loan_id FROM loans) AND (table_name <> 'private_cases' OR (SELECT my_role()) = 'fraud')));   -- history must not give the secret away
-- Writing: only the manager of the loan and credit risk. Audit can never write.
CREATE POLICY add    ON follow_ups FOR INSERT TO loan_app WITH CHECK ((SELECT my_role()) IN ('manager', 'credit_risk') AND loan_id IN (SELECT loan_id FROM loans));
CREATE POLICY change ON follow_ups FOR UPDATE TO loan_app USING ((SELECT my_role()) IN ('manager', 'credit_risk') AND loan_id IN (SELECT loan_id FROM loans));
CREATE POLICY add    ON messages FOR INSERT TO loan_app WITH CHECK ((SELECT my_role()) IN ('manager', 'credit_risk') AND loan_id IN (SELECT loan_id FROM loans)
                                                                    AND (accepted_by IS NULL OR accepted_by = (SELECT me())));
CREATE POLICY add    ON private_cases FOR INSERT TO loan_app WITH CHECK ((SELECT my_role()) IN ('credit_risk', 'fraud') AND opened_by = (SELECT me()));
