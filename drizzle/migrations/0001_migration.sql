ALTER TABLE public.simulations ADD COLUMN history_text text;
ALTER TABLE public.simulations ALTER COLUMN history DROP NOT NULL;
COMMENT ON COLUMN public.simulations.history IS 'DEPRECATED: replaced by history_text (keeps exact JSON key order)';