-- Rename misspelled column options.catergory to options.category.
-- Safe to run more than once: each step only runs when the old name still exists.
-- Run this BEFORE deploying the backend that maps Option.category to column "category",
-- because spring.jpa.hibernate.ddl-auto=validate will refuse to start on a mismatch.

DO $$
BEGIN
	IF EXISTS (
		SELECT 1 FROM information_schema.columns
		WHERE table_schema = current_schema() AND table_name = 'options' AND column_name = 'catergory'
	) THEN
		ALTER TABLE options RENAME COLUMN catergory TO category;
	END IF;

	-- PostgreSQL does not rename the auto-generated unique constraint with the column
	IF EXISTS (
		SELECT 1 FROM pg_constraint
		WHERE conrelid = 'options'::regclass AND conname = 'options_catergory_name_key'
	) THEN
		ALTER TABLE options RENAME CONSTRAINT options_catergory_name_key TO options_category_name_key;
	END IF;
END $$;

-- Verify
SELECT column_name FROM information_schema.columns WHERE table_schema = current_schema() AND table_name = 'options' ORDER BY ordinal_position;
SELECT conname FROM pg_constraint WHERE conrelid = 'options'::regclass;
