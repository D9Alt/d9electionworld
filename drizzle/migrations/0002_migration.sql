CREATE POLICY "sim own read" ON storage.objects FOR SELECT TO authenticated USING (bucket_id = 'simulations' AND (storage.foldername(name))[1] = auth.uid()::text);
CREATE POLICY "sim own insert" ON storage.objects FOR INSERT TO authenticated WITH CHECK (bucket_id = 'simulations' AND (storage.foldername(name))[1] = auth.uid()::text);
CREATE POLICY "sim own update" ON storage.objects FOR UPDATE TO authenticated USING (bucket_id = 'simulations' AND (storage.foldername(name))[1] = auth.uid()::text);
CREATE POLICY "sim own delete" ON storage.objects FOR DELETE TO authenticated USING (bucket_id = 'simulations' AND (storage.foldername(name))[1] = auth.uid()::text);
COMMENT ON COLUMN public.simulations.history_text IS 'DEPRECATED: history now stored gzipped in the simulations storage bucket';