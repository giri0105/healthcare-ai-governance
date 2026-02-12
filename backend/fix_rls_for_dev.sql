-- Fix Row Level Security for Development
-- This allows the anon key to insert/update data for testing
-- Run this in Supabase SQL Editor

-- Add public access policies for development (remove in production!)
CREATE POLICY "Allow public insert on decisions" ON decisions
    FOR INSERT WITH CHECK (true);

CREATE POLICY "Allow public update on decisions" ON decisions  
    FOR UPDATE USING (true);

CREATE POLICY "Allow public delete on decisions" ON decisions
    FOR DELETE USING (true);

CREATE POLICY "Allow public insert on policies" ON policies
    FOR INSERT WITH CHECK (true);

CREATE POLICY "Allow public update on policies" ON policies
    FOR UPDATE USING (true);

CREATE POLICY "Allow public insert on audit_logs" ON audit_logs
    FOR INSERT WITH CHECK (true);

CREATE POLICY "Allow public insert on reviews" ON reviews
    FOR INSERT WITH CHECK (true);

CREATE POLICY "Allow public update on reviews" ON reviews
    FOR UPDATE USING (true);

CREATE POLICY "Allow public insert on documents" ON documents
    FOR INSERT WITH CHECK (true);

CREATE POLICY "Allow public update on documents" ON documents
    FOR UPDATE USING (true);

CREATE POLICY "Allow public insert on agent_executions" ON agent_executions
    FOR INSERT WITH CHECK (true);

-- Note: In production, replace 'true' with proper auth checks like:
-- auth.uid() IS NOT NULL
-- or specific role-based access controls
