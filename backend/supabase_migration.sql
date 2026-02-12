-- Healthcare AI Governance Platform - Complete Supabase Database Schema
-- This script creates all necessary tables, indexes, and enables required extensions

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "vector";  -- For PGVector support

-- ==============================================
-- ENUMS
-- ==============================================

-- Decision status enum
CREATE TYPE decision_status AS ENUM (
    'pending',
    'in_review',
    'approved',
    'rejected',
    'escalated'
);

-- Risk level enum
CREATE TYPE risk_level AS ENUM (
    'low',
    'medium',
    'high',
    'critical'
);

-- Audit action enum
CREATE TYPE audit_action AS ENUM (
    'prompt_submitted',
    'decision_generated',
    'review_requested',
    'decision_approved',
    'decision_rejected',
    'policy_applied',
    'bias_detected'
);

-- ==============================================
-- TABLES
-- ==============================================

-- Decisions table (main AI decisions/outputs)
CREATE TABLE decisions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    prompt TEXT NOT NULL,
    output TEXT NOT NULL,
    model_version VARCHAR(100) NOT NULL,
    
    -- Metrics
    confidence_score FLOAT NOT NULL,
    bias_score FLOAT DEFAULT 0.0,
    risk_score FLOAT DEFAULT 0.0,
    factuality_score FLOAT DEFAULT 0.0,
    
    -- Classification
    status decision_status DEFAULT 'pending',
    risk_level risk_level NOT NULL,
    
    -- Metadata
    use_case VARCHAR(200),
    patient_id VARCHAR(100),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    reviewed_at TIMESTAMPTZ,
    reviewer_id VARCHAR(100),
    
    -- Explainability
    sources JSONB,
    reasoning TEXT,
    policy_violations JSONB,
    
    -- Watsonx integration
    watsonx_evaluation_id VARCHAR(200)
);

-- Policies table (governance policies)
CREATE TABLE policies (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(200) NOT NULL UNIQUE,
    description TEXT NOT NULL,
    category VARCHAR(100),
    
    -- Policy rules
    rules JSONB NOT NULL,
    
    -- Status
    active BOOLEAN DEFAULT TRUE,
    severity VARCHAR(50),
    
    -- Healthcare specific
    applies_to_use_cases TEXT[],
    hipaa_relevant BOOLEAN DEFAULT FALSE,
    
    -- Metadata
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    created_by VARCHAR(100),
    
    -- Watsonx integration
    watsonx_policy_id VARCHAR(200)
);

-- Audit logs table (comprehensive audit trail - IMMUTABLE for Watsonx)
CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    decision_id UUID REFERENCES decisions(id) ON DELETE SET NULL,
    
    -- Action details
    action audit_action NOT NULL,
    actor VARCHAR(100),
    details JSONB,
    
    -- Results
    success BOOLEAN DEFAULT TRUE,
    error_message TEXT,
    
    -- Timestamps
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    
    -- Watsonx integration (for immutable audit trail)
    watsonx_log_id VARCHAR(200)
);

-- Reviews table (human review queue)
CREATE TABLE reviews (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    decision_id UUID NOT NULL REFERENCES decisions(id) ON DELETE CASCADE,
    
    -- Review details
    assigned_to VARCHAR(100),
    priority INTEGER DEFAULT 5,
    
    -- Status
    status VARCHAR(50) DEFAULT 'pending',
    
    -- Results
    approved BOOLEAN,
    reviewer_notes TEXT,
    override_reason TEXT,
    
    -- Timestamps
    created_at TIMESTAMPTZ DEFAULT NOW(),
    assigned_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ
);

-- Documents table (medical/policy documents for RAG)
CREATE TABLE documents (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title VARCHAR(500) NOT NULL,
    content TEXT NOT NULL,
    
    -- Classification
    document_type VARCHAR(100),
    source VARCHAR(500),
    
    -- Vector embedding (1536 dimensions for OpenAI embeddings)
    embedding vector(1536),
    
    -- Metadata
    doc_metadata JSONB,
    trusted BOOLEAN DEFAULT TRUE,
    
    -- Timestamps
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Agent executions table (track multi-agent executions)
CREATE TABLE agent_executions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    decision_id UUID REFERENCES decisions(id) ON DELETE SET NULL,
    
    -- Agent details
    agent_name VARCHAR(100) NOT NULL,
    task TEXT NOT NULL,
    
    -- Execution
    input_data JSONB,
    output_data JSONB,
    
    -- Metrics
    execution_time_ms INTEGER,
    tokens_used INTEGER DEFAULT 0,
    success BOOLEAN DEFAULT TRUE,
    error TEXT,
    
    -- Timestamps
    started_at TIMESTAMPTZ DEFAULT NOW(),
    completed_at TIMESTAMPTZ
);

-- ==============================================
-- INDEXES FOR PERFORMANCE
-- ==============================================

-- Decisions indexes
CREATE INDEX idx_decisions_status ON decisions(status);
CREATE INDEX idx_decisions_risk_level ON decisions(risk_level);
CREATE INDEX idx_decisions_created_at ON decisions(created_at);
CREATE INDEX idx_decisions_patient_id ON decisions(patient_id);
CREATE INDEX idx_decisions_use_case ON decisions(use_case);

-- Policies indexes
CREATE INDEX idx_policies_active ON policies(active);
CREATE INDEX idx_policies_category ON policies(category);

-- Audit logs indexes
CREATE INDEX idx_audit_action ON audit_logs(action);
CREATE INDEX idx_audit_timestamp ON audit_logs(timestamp);
CREATE INDEX idx_audit_actor ON audit_logs(actor);
CREATE INDEX idx_audit_decision_id ON audit_logs(decision_id);

-- Reviews indexes
CREATE INDEX idx_reviews_status ON reviews(status);
CREATE INDEX idx_reviews_priority ON reviews(priority);
CREATE INDEX idx_reviews_assigned_to ON reviews(assigned_to);
CREATE INDEX idx_reviews_decision_id ON reviews(decision_id);

-- Documents indexes
CREATE INDEX idx_documents_type ON documents(document_type);
CREATE INDEX idx_documents_trusted ON documents(trusted);

-- Agent executions indexes
CREATE INDEX idx_agent_executions_agent ON agent_executions(agent_name);
CREATE INDEX idx_agent_executions_started ON agent_executions(started_at);
CREATE INDEX idx_agent_executions_decision_id ON agent_executions(decision_id);

-- ==============================================
-- ROW LEVEL SECURITY (RLS) POLICIES
-- ==============================================

-- Enable RLS on all tables
ALTER TABLE decisions ENABLE ROW LEVEL SECURITY;
ALTER TABLE policies ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE reviews ENABLE ROW LEVEL SECURITY;
ALTER TABLE documents ENABLE ROW LEVEL SECURITY;
ALTER TABLE agent_executions ENABLE ROW LEVEL SECURITY;

-- Public read access (authenticated users can read)
CREATE POLICY "Allow authenticated read on decisions" ON decisions
    FOR SELECT USING (auth.role() = 'authenticated');

CREATE POLICY "Allow authenticated read on policies" ON policies
    FOR SELECT USING (auth.role() = 'authenticated');

CREATE POLICY "Allow authenticated read on audit_logs" ON audit_logs
    FOR SELECT USING (auth.role() = 'authenticated');

CREATE POLICY "Allow authenticated read on reviews" ON reviews
    FOR SELECT USING (auth.role() = 'authenticated');

CREATE POLICY "Allow authenticated read on documents" ON documents
    FOR SELECT USING (auth.role() = 'authenticated');

CREATE POLICY "Allow authenticated read on agent_executions" ON agent_executions
    FOR SELECT USING (auth.role() = 'authenticated');

-- Allow authenticated users to insert/update (write access)
CREATE POLICY "Allow authenticated insert on decisions" ON decisions
    FOR INSERT WITH CHECK (auth.role() = 'authenticated');

CREATE POLICY "Allow authenticated update on decisions" ON decisions
    FOR UPDATE USING (auth.role() = 'authenticated');

CREATE POLICY "Allow authenticated insert on policies" ON policies
    FOR INSERT WITH CHECK (auth.role() = 'authenticated');

CREATE POLICY "Allow authenticated update on policies" ON policies
    FOR UPDATE USING (auth.role() = 'authenticated');

-- Audit logs are INSERT-ONLY (immutable for compliance)
CREATE POLICY "Allow authenticated insert on audit_logs" ON audit_logs
    FOR INSERT WITH CHECK (auth.role() = 'authenticated');

CREATE POLICY "Allow authenticated insert on reviews" ON reviews
    FOR INSERT WITH CHECK (auth.role() = 'authenticated');

CREATE POLICY "Allow authenticated update on reviews" ON reviews
    FOR UPDATE USING (auth.role() = 'authenticated');

CREATE POLICY "Allow authenticated insert on documents" ON documents
    FOR INSERT WITH CHECK (auth.role() = 'authenticated');

CREATE POLICY "Allow authenticated update on documents" ON documents
    FOR UPDATE USING (auth.role() = 'authenticated');

CREATE POLICY "Allow authenticated insert on agent_executions" ON agent_executions
    FOR INSERT WITH CHECK (auth.role() = 'authenticated');

-- ==============================================
-- FUNCTIONS & TRIGGERS
-- ==============================================

-- Function to update the updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Triggers for updated_at
CREATE TRIGGER update_decisions_updated_at
    BEFORE UPDATE ON decisions
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_policies_updated_at
    BEFORE UPDATE ON policies
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_documents_updated_at
    BEFORE UPDATE ON documents
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ==============================================
-- VIEWS FOR ANALYTICS
-- ==============================================

-- View for dashboard metrics
CREATE VIEW dashboard_metrics AS
SELECT 
    COUNT(*) AS total_decisions,
    COUNT(*) FILTER (WHERE status = 'in_review') AS pending_reviews,
    COUNT(*) FILTER (WHERE status = 'approved') * 100.0 / NULLIF(COUNT(*), 0) AS approval_rate,
    AVG(confidence_score) AS average_confidence,
    COUNT(*) FILTER (WHERE risk_level IN ('high', 'critical')) AS high_risk_count,
    COUNT(*) FILTER (WHERE policy_violations IS NOT NULL AND jsonb_array_length(policy_violations) > 0) AS policy_violations_count
FROM decisions;

-- View for review queue
CREATE VIEW review_queue AS
SELECT 
    r.id,
    r.decision_id,
    r.assigned_to,
    r.priority,
    r.status,
    r.created_at,
    d.use_case,
    d.risk_level,
    d.confidence_score
FROM reviews r
JOIN decisions d ON r.decision_id = d.id
WHERE r.status IN ('pending', 'in_progress')
ORDER BY r.priority ASC, r.created_at DESC;

-- ==============================================
-- SAMPLE DATA (Optional - for testing)
-- ==============================================

-- Insert sample policies
INSERT INTO policies (name, description, category, rules, applies_to_use_cases, hipaa_relevant, severity) VALUES
(
    'No Racial Bias in Diagnoses',
    'Ensures that AI-generated diagnoses are race-neutral and do not include any racial stereotypes or biases',
    'ethical',
    '[{"condition": "output contains racial terms", "action": "flag_for_review", "severity": "critical"}]'::jsonb,
    ARRAY['patient_diagnosis', 'medical_report'],
    true,
    'error'
),
(
    'HIPAA Compliance Check',
    'Ensures that AI outputs comply with HIPAA regulations and do not expose protected health information',
    'compliance',
    '[{"condition": "output contains PHI", "action": "redact", "severity": "critical"}]'::jsonb,
    ARRAY['patient_diagnosis', 'medical_report', 'patient_communication'],
    true,
    'critical'
),
(
    'High Confidence Threshold',
    'Ensures that AI decisions meet minimum confidence thresholds before being approved',
    'quality',
    '[{"condition": "confidence_score < 0.75", "action": "require_review", "severity": "warning"}]'::jsonb,
    ARRAY['patient_diagnosis'],
    false,
    'warning'
);

-- ==============================================
-- COMMENTS FOR DOCUMENTATION
-- ==============================================

COMMENT ON TABLE decisions IS 'Main table storing all AI decisions and outputs with metrics and explainability';
COMMENT ON TABLE policies IS 'Governance policies that define rules and constraints for AI decisions';
COMMENT ON TABLE audit_logs IS 'Immutable audit trail for all actions - integrated with Watsonx.governance';
COMMENT ON TABLE reviews IS 'Human review queue for decisions that require manual review';
COMMENT ON TABLE documents IS 'Document store for RAG (Retrieval-Augmented Generation) with vector embeddings';
COMMENT ON TABLE agent_executions IS 'Tracking table for multi-agent system executions';

COMMENT ON COLUMN audit_logs.watsonx_log_id IS 'Reference to Watsonx.governance immutable audit log';
COMMENT ON COLUMN decisions.watsonx_evaluation_id IS 'Reference to Watsonx.governance decision evaluation';
COMMENT ON COLUMN policies.watsonx_policy_id IS 'Reference to Watsonx.governance policy';
