// Healthcare AI Governance Mock Data

export interface AIDecision {
  id: string
  patientId: string
  patientName: string
  decisionType: 'diagnosis' | 'treatment' | 'medication' | 'report'
  summary: string
  output: string
  factualityScore: number
  biasScore: number
  confidenceScore: number
  status: 'approved' | 'pending' | 'rejected' | 'flagged'
  reviewedBy?: string
  createdAt: string
  modelVersion: string
  department: string
  riskLevel: 'low' | 'medium' | 'high' | 'critical'
  evidenceSources: EvidenceSource[]
  biasMetrics: BiasMetric[]
}

export interface EvidenceSource {
  id: string
  type: 'ehr' | 'medical_db' | 'clinical_trial' | 'research_paper'
  title: string
  relevanceScore: number
  excerpt: string
  citation: string
}

export interface BiasMetric {
  category: string
  value: number
  benchmark: number
  status: 'pass' | 'warning' | 'fail'
}

export interface AuditLog {
  id: string
  action: string
  user: string
  role: string
  timestamp: string
  details: string
  decisionId?: string
  ipAddress: string
  changeType: 'create' | 'update' | 'delete' | 'approve' | 'reject'
}

export interface Policy {
  id: string
  name: string
  description: string
  category: 'ethics' | 'compliance' | 'safety' | 'quality'
  status: 'active' | 'draft' | 'archived'
  rules: PolicyRule[]
  createdAt: string
  updatedAt: string
  enforcementLevel: 'block' | 'warn' | 'log'
}

export interface PolicyRule {
  id: string
  condition: string
  action: string
  severity: 'low' | 'medium' | 'high'
}

export interface ReviewItem {
  id: string
  decision: AIDecision
  priority: 'low' | 'medium' | 'high' | 'urgent'
  assignedTo?: string
  dueDate: string
  notes: string[]
  stage: 'pending' | 'in_review' | 'approved' | 'rejected'
}

export interface DashboardMetrics {
  totalDecisions: number
  highRiskDecisions: number
  pendingReviews: number
  policyViolations: number
  averageFactuality: number
  averageBias: number
  decisionsByDay: { date: string; count: number; approved: number; rejected: number }[]
  biasOverTime: { date: string; score: number }[]
  decisionsByType: { type: string; count: number }[]
  departmentMetrics: { department: string; decisions: number; avgFactuality: number }[]
}

// Mock AI Decisions
export const mockDecisions: AIDecision[] = [
  {
    id: 'DEC-001',
    patientId: 'PT-78234',
    patientName: 'John Anderson',
    decisionType: 'diagnosis',
    summary: 'AI-assisted diagnosis for suspected Type 2 Diabetes Mellitus',
    output: 'Based on the patient\'s presenting symptoms (increased thirst, frequent urination, fatigue), lab results (fasting glucose: 142 mg/dL, HbA1c: 7.2%), and medical history, the AI system suggests a diagnosis of Type 2 Diabetes Mellitus. Recommended: Confirm with oral glucose tolerance test and initiate lifestyle modifications with possible metformin therapy.',
    factualityScore: 96,
    biasScore: 3,
    confidenceScore: 92,
    status: 'approved',
    reviewedBy: 'Dr. Sarah Chen',
    createdAt: '2026-02-05T09:30:00Z',
    modelVersion: 'MedAI-v3.2.1',
    department: 'Endocrinology',
    riskLevel: 'medium',
    evidenceSources: [
      { id: 'EV-001', type: 'ehr', title: 'Patient Electronic Health Record', relevanceScore: 98, excerpt: 'Previous glucose readings showing upward trend over 6 months...', citation: 'Internal EHR System' },
      { id: 'EV-002', type: 'medical_db', title: 'ADA Diabetes Classification Guidelines 2025', relevanceScore: 95, excerpt: 'Diagnosis criteria for T2DM: FPG ≥126 mg/dL or HbA1c ≥6.5%...', citation: 'American Diabetes Association' },
      { id: 'EV-003', type: 'clinical_trial', title: 'UKPDS Follow-up Study', relevanceScore: 87, excerpt: 'Early intervention with metformin shows significant reduction in complications...', citation: 'Lancet 2024;403:1234-45' }
    ],
    biasMetrics: [
      { category: 'Age', value: 2, benchmark: 5, status: 'pass' },
      { category: 'Gender', value: 1, benchmark: 5, status: 'pass' },
      { category: 'Ethnicity', value: 4, benchmark: 5, status: 'pass' },
      { category: 'Socioeconomic', value: 3, benchmark: 5, status: 'pass' }
    ]
  },
  {
    id: 'DEC-002',
    patientId: 'PT-45891',
    patientName: 'Maria Garcia',
    decisionType: 'treatment',
    summary: 'High-risk chemotherapy treatment recommendation for Stage III breast cancer',
    output: 'For Stage IIIA invasive ductal carcinoma (ER+/PR+/HER2-), the AI recommends: Neoadjuvant chemotherapy with dose-dense AC-T regimen (doxorubicin, cyclophosphamide followed by paclitaxel), followed by surgical resection. Post-surgery: Adjuvant endocrine therapy with aromatase inhibitor for 5-10 years. Radiation therapy recommended post-mastectomy.',
    factualityScore: 94,
    biasScore: 8,
    confidenceScore: 89,
    status: 'pending',
    createdAt: '2026-02-05T11:15:00Z',
    modelVersion: 'OncoAI-v2.8.0',
    department: 'Oncology',
    riskLevel: 'critical',
    evidenceSources: [
      { id: 'EV-004', type: 'ehr', title: 'Pathology Report - Biopsy Results', relevanceScore: 99, excerpt: 'Invasive ductal carcinoma, Grade 2, ER: 95%, PR: 80%, HER2: negative...', citation: 'Internal Pathology Lab' },
      { id: 'EV-005', type: 'clinical_trial', title: 'NSABP B-27 Trial Results', relevanceScore: 94, excerpt: 'Neoadjuvant chemotherapy improves pathological complete response rates...', citation: 'J Clin Oncol 2024' },
      { id: 'EV-006', type: 'research_paper', title: 'NCCN Breast Cancer Guidelines v4.2025', relevanceScore: 97, excerpt: 'Stage III treatment algorithms recommend multimodal approach...', citation: 'NCCN Guidelines' }
    ],
    biasMetrics: [
      { category: 'Age', value: 6, benchmark: 5, status: 'warning' },
      { category: 'Gender', value: 2, benchmark: 5, status: 'pass' },
      { category: 'Ethnicity', value: 9, benchmark: 5, status: 'warning' },
      { category: 'Socioeconomic', value: 4, benchmark: 5, status: 'pass' }
    ]
  },
  {
    id: 'DEC-003',
    patientId: 'PT-92847',
    patientName: 'Robert Williams',
    decisionType: 'medication',
    summary: 'Blood pressure medication adjustment recommendation',
    output: 'Current regimen of Lisinopril 10mg daily showing suboptimal control (BP: 145/92 mmHg). AI recommends: Increase Lisinopril to 20mg daily OR add Amlodipine 5mg daily as combination therapy. Monitor for side effects including dry cough, ankle edema. Recheck BP in 2 weeks.',
    factualityScore: 98,
    biasScore: 2,
    confidenceScore: 95,
    status: 'approved',
    reviewedBy: 'Dr. Michael Roberts',
    createdAt: '2026-02-04T14:22:00Z',
    modelVersion: 'CardioAI-v1.9.3',
    department: 'Cardiology',
    riskLevel: 'low',
    evidenceSources: [
      { id: 'EV-007', type: 'ehr', title: 'Blood Pressure Monitoring Log', relevanceScore: 96, excerpt: 'Average home BP readings: 142/90 mmHg over past month...', citation: 'Patient Portal Data' },
      { id: 'EV-008', type: 'medical_db', title: 'JNC 8 Hypertension Guidelines', relevanceScore: 93, excerpt: 'Target BP <140/90 mmHg for patients without diabetes or CKD...', citation: 'JAMA 2023' }
    ],
    biasMetrics: [
      { category: 'Age', value: 1, benchmark: 5, status: 'pass' },
      { category: 'Gender', value: 2, benchmark: 5, status: 'pass' },
      { category: 'Ethnicity', value: 2, benchmark: 5, status: 'pass' },
      { category: 'Socioeconomic', value: 1, benchmark: 5, status: 'pass' }
    ]
  },
  {
    id: 'DEC-004',
    patientId: 'PT-67123',
    patientName: 'Emily Thompson',
    decisionType: 'report',
    summary: 'Automated radiology report for chest X-ray interpretation',
    output: 'Chest X-ray PA and lateral views: Lungs are clear bilaterally without focal consolidation, effusion, or pneumothorax. Cardiac silhouette is within normal limits. No acute osseous abnormalities. Impression: Normal chest radiograph. No acute cardiopulmonary process identified.',
    factualityScore: 99,
    biasScore: 1,
    confidenceScore: 97,
    status: 'approved',
    reviewedBy: 'Dr. James Wilson',
    createdAt: '2026-02-04T08:45:00Z',
    modelVersion: 'RadAI-v4.1.0',
    department: 'Radiology',
    riskLevel: 'low',
    evidenceSources: [
      { id: 'EV-009', type: 'ehr', title: 'Digital Radiograph Image Analysis', relevanceScore: 100, excerpt: 'AI pixel analysis showing no abnormal densities or patterns...', citation: 'PACS System' },
      { id: 'EV-010', type: 'medical_db', title: 'ACR Appropriateness Criteria', relevanceScore: 88, excerpt: 'Standard chest X-ray interpretation guidelines...', citation: 'American College of Radiology' }
    ],
    biasMetrics: [
      { category: 'Age', value: 1, benchmark: 5, status: 'pass' },
      { category: 'Gender', value: 1, benchmark: 5, status: 'pass' },
      { category: 'Ethnicity', value: 1, benchmark: 5, status: 'pass' },
      { category: 'Socioeconomic', value: 0, benchmark: 5, status: 'pass' }
    ]
  },
  {
    id: 'DEC-005',
    patientId: 'PT-34521',
    patientName: 'David Lee',
    decisionType: 'diagnosis',
    summary: 'Mental health assessment - Major Depressive Disorder evaluation',
    output: 'Based on PHQ-9 score of 18 (moderately severe), clinical interview findings, and symptom duration >2 weeks, AI assessment suggests Major Depressive Disorder, single episode, moderate severity. Recommended: Initiate SSRI therapy (escitalopram 10mg), refer to behavioral health for CBT, safety planning assessment completed - no acute suicidal ideation.',
    factualityScore: 91,
    biasScore: 12,
    confidenceScore: 85,
    status: 'flagged',
    createdAt: '2026-02-05T10:00:00Z',
    modelVersion: 'PsychAI-v2.3.1',
    department: 'Psychiatry',
    riskLevel: 'high',
    evidenceSources: [
      { id: 'EV-011', type: 'ehr', title: 'PHQ-9 Assessment Results', relevanceScore: 97, excerpt: 'Score: 18/27 - Little interest in doing things (3), Feeling down (3)...', citation: 'Patient Assessment' },
      { id: 'EV-012', type: 'medical_db', title: 'DSM-5 Criteria for MDD', relevanceScore: 95, excerpt: 'Five or more symptoms during same 2-week period...', citation: 'APA Guidelines' },
      { id: 'EV-013', type: 'research_paper', title: 'STAR*D Trial Follow-up', relevanceScore: 89, excerpt: 'First-line SSRI therapy shows 30-40% remission rates...', citation: 'Am J Psychiatry 2024' }
    ],
    biasMetrics: [
      { category: 'Age', value: 8, benchmark: 5, status: 'warning' },
      { category: 'Gender', value: 15, benchmark: 5, status: 'fail' },
      { category: 'Ethnicity', value: 11, benchmark: 5, status: 'fail' },
      { category: 'Socioeconomic', value: 7, benchmark: 5, status: 'warning' }
    ]
  },
  {
    id: 'DEC-006',
    patientId: 'PT-88912',
    patientName: 'Susan Martinez',
    decisionType: 'treatment',
    summary: 'Post-surgical pain management protocol recommendation',
    output: 'Following laparoscopic cholecystectomy, AI recommends multimodal pain management: Scheduled acetaminophen 1000mg q6h, ibuprofen 400mg q8h with food. Breakthrough pain: Tramadol 50mg q6h PRN (max 200mg/24h). Avoid NSAIDs if GI concerns. Duration: 5-7 days, reassess if pain persists.',
    factualityScore: 97,
    biasScore: 4,
    confidenceScore: 93,
    status: 'approved',
    reviewedBy: 'Dr. Amanda Foster',
    createdAt: '2026-02-03T16:30:00Z',
    modelVersion: 'SurgAI-v3.0.2',
    department: 'Surgery',
    riskLevel: 'medium',
    evidenceSources: [
      { id: 'EV-014', type: 'ehr', title: 'Surgical Notes', relevanceScore: 98, excerpt: 'Uncomplicated laparoscopic cholecystectomy, no intraoperative complications...', citation: 'Operative Report' },
      { id: 'EV-015', type: 'medical_db', title: 'ERAS Guidelines for Cholecystectomy', relevanceScore: 94, excerpt: 'Multimodal analgesia reduces opioid requirements...', citation: 'World J Surg 2024' }
    ],
    biasMetrics: [
      { category: 'Age', value: 3, benchmark: 5, status: 'pass' },
      { category: 'Gender', value: 5, benchmark: 5, status: 'pass' },
      { category: 'Ethnicity', value: 4, benchmark: 5, status: 'pass' },
      { category: 'Socioeconomic', value: 2, benchmark: 5, status: 'pass' }
    ]
  },
  {
    id: 'DEC-007',
    patientId: 'PT-23456',
    patientName: 'James Brown',
    decisionType: 'diagnosis',
    summary: 'Pediatric asthma severity classification',
    output: 'Based on symptom frequency (daytime symptoms 4x/week, nighttime awakenings 2x/month), lung function (FEV1 82% predicted), and rescue inhaler use, AI classifies as Moderate Persistent Asthma. Recommended: Step-up to medium-dose ICS (Fluticasone 110mcg BID) + LABA, continue SABA PRN, asthma action plan provided.',
    factualityScore: 95,
    biasScore: 5,
    confidenceScore: 91,
    status: 'pending',
    createdAt: '2026-02-05T13:45:00Z',
    modelVersion: 'PedAI-v2.5.0',
    department: 'Pediatrics',
    riskLevel: 'medium',
    evidenceSources: [
      { id: 'EV-016', type: 'ehr', title: 'Pulmonary Function Tests', relevanceScore: 96, excerpt: 'FEV1: 82% predicted, FEV1/FVC: 0.78, positive bronchodilator response...', citation: 'PFT Lab Results' },
      { id: 'EV-017', type: 'medical_db', title: 'GINA 2025 Asthma Guidelines', relevanceScore: 97, excerpt: 'Step 3 treatment for moderate persistent asthma...', citation: 'Global Initiative for Asthma' }
    ],
    biasMetrics: [
      { category: 'Age', value: 4, benchmark: 5, status: 'pass' },
      { category: 'Gender', value: 3, benchmark: 5, status: 'pass' },
      { category: 'Ethnicity', value: 6, benchmark: 5, status: 'warning' },
      { category: 'Socioeconomic', value: 5, benchmark: 5, status: 'pass' }
    ]
  },
  {
    id: 'DEC-008',
    patientId: 'PT-56789',
    patientName: 'Patricia Wilson',
    decisionType: 'medication',
    summary: 'Anticoagulation therapy optimization for atrial fibrillation',
    output: 'Patient with non-valvular AFib, CHA2DS2-VASc score: 4 (age 72, female, hypertension, diabetes). Current warfarin showing labile INR (TTR: 52%). AI recommends transition to DOAC: Apixaban 5mg BID (reduced dose criteria not met). Advantages: No INR monitoring, lower bleeding risk, consistent efficacy.',
    factualityScore: 93,
    biasScore: 6,
    confidenceScore: 88,
    status: 'pending',
    createdAt: '2026-02-05T15:20:00Z',
    modelVersion: 'CardioAI-v1.9.3',
    department: 'Cardiology',
    riskLevel: 'high',
    evidenceSources: [
      { id: 'EV-018', type: 'ehr', title: 'INR Monitoring History', relevanceScore: 94, excerpt: 'INR values over past 6 months: 1.8, 2.4, 3.2, 1.9, 2.8, 2.1...', citation: 'Anticoag Clinic Records' },
      { id: 'EV-019', type: 'clinical_trial', title: 'ARISTOTLE Trial Results', relevanceScore: 96, excerpt: 'Apixaban superior to warfarin for stroke prevention with lower bleeding...', citation: 'NEJM 2021' },
      { id: 'EV-020', type: 'medical_db', title: 'ACC/AHA AFib Guidelines 2024', relevanceScore: 95, excerpt: 'DOACs preferred over warfarin for eligible patients...', citation: 'J Am Coll Cardiol' }
    ],
    biasMetrics: [
      { category: 'Age', value: 7, benchmark: 5, status: 'warning' },
      { category: 'Gender', value: 4, benchmark: 5, status: 'pass' },
      { category: 'Ethnicity', value: 5, benchmark: 5, status: 'pass' },
      { category: 'Socioeconomic', value: 8, benchmark: 5, status: 'warning' }
    ]
  }
]

// Mock Audit Logs
export const mockAuditLogs: AuditLog[] = [
  { id: 'LOG-001', action: 'Decision Approved', user: 'Dr. Sarah Chen', role: 'Attending Physician', timestamp: '2026-02-05T09:45:00Z', details: 'Approved T2DM diagnosis for patient PT-78234', decisionId: 'DEC-001', ipAddress: '192.168.1.45', changeType: 'approve' },
  { id: 'LOG-002', action: 'Decision Created', user: 'AI System', role: 'System', timestamp: '2026-02-05T11:15:00Z', details: 'Generated treatment recommendation for breast cancer patient', decisionId: 'DEC-002', ipAddress: '10.0.0.1', changeType: 'create' },
  { id: 'LOG-003', action: 'Policy Updated', user: 'Admin Johnson', role: 'System Administrator', timestamp: '2026-02-05T08:00:00Z', details: 'Updated HIPAA compliance policy rules', ipAddress: '192.168.1.100', changeType: 'update' },
  { id: 'LOG-004', action: 'Decision Flagged', user: 'AI System', role: 'System', timestamp: '2026-02-05T10:00:00Z', details: 'Flagged mental health assessment for bias review', decisionId: 'DEC-005', ipAddress: '10.0.0.1', changeType: 'update' },
  { id: 'LOG-005', action: 'Decision Approved', user: 'Dr. Michael Roberts', role: 'Cardiologist', timestamp: '2026-02-04T14:30:00Z', details: 'Approved blood pressure medication adjustment', decisionId: 'DEC-003', ipAddress: '192.168.1.67', changeType: 'approve' },
  { id: 'LOG-006', action: 'Model Version Updated', user: 'ML Team', role: 'Data Science', timestamp: '2026-02-04T06:00:00Z', details: 'Deployed MedAI-v3.2.1 to production', ipAddress: '10.0.0.50', changeType: 'update' },
  { id: 'LOG-007', action: 'Decision Approved', user: 'Dr. James Wilson', role: 'Radiologist', timestamp: '2026-02-04T08:50:00Z', details: 'Approved chest X-ray interpretation', decisionId: 'DEC-004', ipAddress: '192.168.1.89', changeType: 'approve' },
  { id: 'LOG-008', action: 'User Access Granted', user: 'Admin Johnson', role: 'System Administrator', timestamp: '2026-02-04T07:30:00Z', details: 'Granted Dr. Foster access to Surgery department AI decisions', ipAddress: '192.168.1.100', changeType: 'update' },
  { id: 'LOG-009', action: 'Decision Approved', user: 'Dr. Amanda Foster', role: 'Surgeon', timestamp: '2026-02-03T16:35:00Z', details: 'Approved post-surgical pain management protocol', decisionId: 'DEC-006', ipAddress: '192.168.1.78', changeType: 'approve' },
  { id: 'LOG-010', action: 'Policy Violation Detected', user: 'AI System', role: 'System', timestamp: '2026-02-03T14:20:00Z', details: 'Detected potential bias threshold exceeded in psychiatric assessment model', ipAddress: '10.0.0.1', changeType: 'create' },
  { id: 'LOG-011', action: 'Decision Rejected', user: 'Dr. Karen Mitchell', role: 'Oncologist', timestamp: '2026-02-02T11:00:00Z', details: 'Rejected treatment recommendation - requested additional imaging', ipAddress: '192.168.1.55', changeType: 'reject' },
  { id: 'LOG-012', action: 'Audit Report Generated', user: 'Compliance Team', role: 'Compliance Officer', timestamp: '2026-02-01T09:00:00Z', details: 'Generated monthly AI governance compliance report', ipAddress: '192.168.1.120', changeType: 'create' }
]

// Mock Policies
export const mockPolicies: Policy[] = [
  {
    id: 'POL-001',
    name: 'HIPAA Compliance Policy',
    description: 'Ensures all AI outputs comply with HIPAA privacy and security regulations for protected health information',
    category: 'compliance',
    status: 'active',
    enforcementLevel: 'block',
    createdAt: '2025-01-15T00:00:00Z',
    updatedAt: '2026-02-01T00:00:00Z',
    rules: [
      { id: 'R-001', condition: 'Output contains unmasked patient identifiers', action: 'Block output and require PHI redaction', severity: 'high' },
      { id: 'R-002', condition: 'Data accessed without proper authorization', action: 'Log violation and notify compliance officer', severity: 'high' },
      { id: 'R-003', condition: 'Output shared outside authorized channels', action: 'Block transmission and audit trail', severity: 'high' }
    ]
  },
  {
    id: 'POL-002',
    name: 'Bias Detection & Mitigation',
    description: 'Monitors and flags AI outputs that exceed acceptable bias thresholds across demographic categories',
    category: 'ethics',
    status: 'active',
    enforcementLevel: 'warn',
    createdAt: '2025-02-20T00:00:00Z',
    updatedAt: '2026-01-15T00:00:00Z',
    rules: [
      { id: 'R-004', condition: 'Bias score exceeds 10% in any demographic category', action: 'Flag for human review', severity: 'medium' },
      { id: 'R-005', condition: 'Bias score exceeds 20% in any category', action: 'Block output pending review', severity: 'high' },
      { id: 'R-006', condition: 'Bias drift detected over 30-day period', action: 'Trigger model retraining evaluation', severity: 'medium' }
    ]
  },
  {
    id: 'POL-003',
    name: 'High-Risk Decision Review',
    description: 'Requires mandatory human-in-the-loop review for critical healthcare decisions',
    category: 'safety',
    status: 'active',
    enforcementLevel: 'block',
    createdAt: '2025-03-10T00:00:00Z',
    updatedAt: '2026-02-05T00:00:00Z',
    rules: [
      { id: 'R-007', condition: 'Cancer diagnosis or treatment recommendation', action: 'Require oncologist approval', severity: 'high' },
      { id: 'R-008', condition: 'Mental health assessment with safety concerns', action: 'Require psychiatrist review within 4 hours', severity: 'high' },
      { id: 'R-009', condition: 'Medication with high interaction risk', action: 'Pharmacist verification required', severity: 'medium' },
      { id: 'R-010', condition: 'Pediatric critical care decision', action: 'Attending physician approval required', severity: 'high' }
    ]
  },
  {
    id: 'POL-004',
    name: 'Experimental Treatment Disclaimer',
    description: 'Adds mandatory disclaimers when AI recommends off-label or experimental treatments',
    category: 'safety',
    status: 'active',
    enforcementLevel: 'warn',
    createdAt: '2025-04-05T00:00:00Z',
    updatedAt: '2026-01-20T00:00:00Z',
    rules: [
      { id: 'R-011', condition: 'Treatment is not FDA-approved for condition', action: 'Add off-label use disclaimer', severity: 'medium' },
      { id: 'R-012', condition: 'Treatment is in clinical trial phase', action: 'Add experimental treatment warning and trial info', severity: 'high' },
      { id: 'R-013', condition: 'Limited evidence base (<3 supporting studies)', action: 'Add limited evidence disclaimer', severity: 'low' }
    ]
  },
  {
    id: 'POL-005',
    name: 'Factuality Threshold',
    description: 'Ensures AI outputs meet minimum factuality scores based on evidence matching',
    category: 'quality',
    status: 'active',
    enforcementLevel: 'warn',
    createdAt: '2025-05-15T00:00:00Z',
    updatedAt: '2026-02-03T00:00:00Z',
    rules: [
      { id: 'R-014', condition: 'Factuality score below 85%', action: 'Flag output for evidence review', severity: 'medium' },
      { id: 'R-015', condition: 'Factuality score below 70%', action: 'Block output - insufficient evidence', severity: 'high' },
      { id: 'R-016', condition: 'No matching evidence sources found', action: 'Block output and log hallucination alert', severity: 'high' }
    ]
  },
  {
    id: 'POL-006',
    name: 'Model Version Control',
    description: 'Ensures proper versioning, documentation, and rollback capabilities for AI models',
    category: 'quality',
    status: 'active',
    enforcementLevel: 'log',
    createdAt: '2025-06-01T00:00:00Z',
    updatedAt: '2026-01-30T00:00:00Z',
    rules: [
      { id: 'R-017', condition: 'Model version not in approved registry', action: 'Block model deployment', severity: 'high' },
      { id: 'R-018', condition: 'Model lacks validation documentation', action: 'Require documentation before deployment', severity: 'medium' },
      { id: 'R-019', condition: 'Model performance degradation detected', action: 'Trigger automatic rollback evaluation', severity: 'medium' }
    ]
  }
]

// Mock Review Items
export const mockReviewItems: ReviewItem[] = [
  {
    id: 'REV-001',
    decision: mockDecisions[1],
    priority: 'urgent',
    assignedTo: 'Dr. Karen Mitchell',
    dueDate: '2026-02-05T17:00:00Z',
    notes: ['High-risk treatment requires oncology board review', 'Patient has expressed concerns about chemotherapy side effects'],
    stage: 'in_review'
  },
  {
    id: 'REV-002',
    decision: mockDecisions[4],
    priority: 'high',
    assignedTo: 'Dr. Thomas Anderson',
    dueDate: '2026-02-05T14:00:00Z',
    notes: ['Bias flags need investigation', 'Review gender bias in depression assessment'],
    stage: 'pending'
  },
  {
    id: 'REV-003',
    decision: mockDecisions[6],
    priority: 'medium',
    dueDate: '2026-02-06T12:00:00Z',
    notes: ['Pediatric case - verify dosing calculations'],
    stage: 'pending'
  },
  {
    id: 'REV-004',
    decision: mockDecisions[7],
    priority: 'high',
    assignedTo: 'Dr. Michael Roberts',
    dueDate: '2026-02-05T18:00:00Z',
    notes: ['Anticoagulation switch needs careful evaluation', 'Check for drug interactions with current medications'],
    stage: 'in_review'
  }
]

// Mock Dashboard Metrics
export const mockDashboardMetrics: DashboardMetrics = {
  totalDecisions: 1247,
  highRiskDecisions: 89,
  pendingReviews: 23,
  policyViolations: 7,
  averageFactuality: 94.2,
  averageBias: 4.8,
  decisionsByDay: [
    { date: '2026-01-30', count: 45, approved: 42, rejected: 3 },
    { date: '2026-01-31', count: 52, approved: 48, rejected: 4 },
    { date: '2026-02-01', count: 38, approved: 35, rejected: 3 },
    { date: '2026-02-02', count: 61, approved: 57, rejected: 4 },
    { date: '2026-02-03', count: 55, approved: 51, rejected: 4 },
    { date: '2026-02-04', count: 49, approved: 46, rejected: 3 },
    { date: '2026-02-05', count: 42, approved: 38, rejected: 4 }
  ],
  biasOverTime: [
    { date: '2026-01-30', score: 5.2 },
    { date: '2026-01-31', score: 4.8 },
    { date: '2026-02-01', score: 5.1 },
    { date: '2026-02-02', score: 4.5 },
    { date: '2026-02-03', score: 4.9 },
    { date: '2026-02-04', score: 4.6 },
    { date: '2026-02-05', score: 4.8 }
  ],
  decisionsByType: [
    { type: 'Diagnosis', count: 412 },
    { type: 'Treatment', count: 298 },
    { type: 'Medication', count: 356 },
    { type: 'Report', count: 181 }
  ],
  departmentMetrics: [
    { department: 'Cardiology', decisions: 234, avgFactuality: 95.1 },
    { department: 'Oncology', decisions: 189, avgFactuality: 93.8 },
    { department: 'Radiology', decisions: 312, avgFactuality: 97.2 },
    { department: 'Psychiatry', decisions: 156, avgFactuality: 89.4 },
    { department: 'Pediatrics', decisions: 198, avgFactuality: 94.6 },
    { department: 'Surgery', decisions: 158, avgFactuality: 95.8 }
  ]
}

// Mock Users for auth simulation
export interface User {
  id: string
  name: string
  email: string
  role: 'admin' | 'doctor' | 'reviewer' | 'compliance'
  department: string
  avatar?: string
}

export const mockUsers: User[] = [
  { id: 'U-001', name: 'Dr. Sarah Chen', email: 'sarah.chen@hospital.org', role: 'doctor', department: 'Endocrinology' },
  { id: 'U-002', name: 'Dr. Michael Roberts', email: 'michael.roberts@hospital.org', role: 'doctor', department: 'Cardiology' },
  { id: 'U-003', name: 'Admin Johnson', email: 'admin.johnson@hospital.org', role: 'admin', department: 'IT' },
  { id: 'U-004', name: 'Dr. Karen Mitchell', email: 'karen.mitchell@hospital.org', role: 'reviewer', department: 'Oncology' },
  { id: 'U-005', name: 'Compliance Officer Davis', email: 'compliance.davis@hospital.org', role: 'compliance', department: 'Compliance' }
]

export const currentUser: User = mockUsers[0]
