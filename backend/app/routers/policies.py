"""Policies Router"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
from typing import Optional, List
import json

from app.core.database import get_db
from app.models import schemas
from app.models.database import Policy, Decision, Document
from app.services.file_processor import file_processor
from app.services.watsonx_governance import WatsonxGovernanceService

router = APIRouter()
watsonx_service = WatsonxGovernanceService()


@router.post("/", response_model=schemas.PolicyResponse, status_code=201)
async def create_policy(
    request: schemas.PolicyRequest,
    db: AsyncSession = Depends(get_db)
):
    """Create new governance policy"""
    policy = Policy(
        name=request.name,
        description=request.description,
        category=request.category,
        rules=request.rules,
        applies_to_use_cases=request.applies_to_use_cases,
        hipaa_relevant=request.hipaa_relevant,
        severity=request.severity,
        active=True
    )
    
    db.add(policy)
    await db.commit()
    await db.refresh(policy)
    
    return schemas.PolicyResponse(
        id=policy.id,
        name=policy.name,
        description=policy.description,
        category=policy.category,
        rules=policy.rules,
        active=policy.active,
        applies_to_use_cases=policy.applies_to_use_cases or [],
        hipaa_relevant=policy.hipaa_relevant,
        created_at=policy.created_at,
        watsonx_policy_id=policy.watsonx_policy_id
    )


@router.post("/upload", response_model=schemas.PolicyResponse, status_code=201)
async def create_policy_from_file(
    name: str = Form(...),
    domain: str = Form("healthcare"),
    enforcement_level: str = Form("advisory"),
    custom_requirements: Optional[str] = Form(None),
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Create new governance policy from uploaded file
    Supports PDF, DOCX, TXT formats
    Auto-extracts text and intelligently parses policy content
    """
    try:
        # Read file content
        file_content = await file.read()
        file_size = len(file_content)
        
        # Validate file
        is_valid, error_msg = file_processor.validate_file(
            file.filename,
            file.content_type,
            file_size
        )
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Extract text from file
        extracted_text = await file_processor.extract_text(file_content, file.filename)
        if not extracted_text or len(extracted_text) < 50:
            raise HTTPException(
                status_code=400,
                detail="Could not extract sufficient text from file. Please check the file content."
            )
        
        # Parse policy content using intelligent parsing
        parsed_data = file_processor.parse_policy_content(extracted_text)
        
        # Generate policy summary
        summary = file_processor.generate_policy_summary(parsed_data, extracted_text)
        
        # Combine extracted rules with custom requirements
        all_rules = parsed_data["rules"].copy()
        if custom_requirements:
            all_rules.append(f"Custom: {custom_requirements}")
        if parsed_data["requirements"]:
            all_rules.extend([f"Requirement: {req}" for req in parsed_data["requirements"][:5]])
        
        # Determine category based on domain and content
        category = "compliance"
        if "clinical" in extracted_text.lower() or "diagnosis" in extracted_text.lower():
            category = "clinical_safety"
        elif "privacy" in extracted_text.lower() or "confidential" in extracted_text.lower():
            category = "data_privacy"
        elif "bias" in extracted_text.lower() or "fairness" in extracted_text.lower():
            category = "bias_fairness"
        
        # Determine severity based on enforcement level
        severity = "high" if enforcement_level == "blocking" else "medium"
        
        # Check if HIPAA relevant
        hipaa_relevant = any(term in extracted_text.lower() for term in ['hipaa', 'phi', 'protected health', 'patient data'])
        
        # Create policy in database
        policy = Policy(
            name=name,
            description=summary,
            category=category,
            rules=all_rules[:10],  # Limit to top 10 rules
            applies_to_use_cases=["diagnosis", "treatment", "patient_interaction"] if hipaa_relevant else ["general"],
            hipaa_relevant=hipaa_relevant,
            severity=severity,
            active=True
        )
        
        db.add(policy)
        await db.commit()
        await db.refresh(policy)
        
        # Register policy with Watsonx.governance
        try:
            watsonx_policy_id = await watsonx_service.register_policy(
                policy_name=name,
                policy_content={
                    "rules": all_rules,
                    "enforcement_level": enforcement_level,
                    "domain": domain,
                    "category": category,
                    "hipaa_relevant": hipaa_relevant,
                    "extracted_from": file.filename,
                    "parsed_data": parsed_data
                }
            )
            
            if watsonx_policy_id:
                policy.watsonx_policy_id = watsonx_policy_id
                await db.commit()
                await db.refresh(policy)
        except Exception as e:
            # Log error but don't fail - policy is already created
            print(f"Warning: Could not register policy with Watsonx: {str(e)}")
        
        # Log audit event
        await watsonx_service.log_audit_event(
            decision_id=None,
            action="policy_created",
            actor="system",
            details={
                "policy_id": str(policy.id),
                "policy_name": name,
                "source_file": file.filename,
                "enforcement_level": enforcement_level,
                "rules_count": len(all_rules),
                "auto_parsed": True
            }
        )
        
        # Trigger compliance scanning of existing decisions
        # This runs in the background (fire-and-forget)
        try:
            await scan_existing_decisions_for_compliance(policy.id, all_rules, db)
        except Exception as e:
            print(f"Warning: Could not scan existing decisions: {str(e)}")
        
        return schemas.PolicyResponse(
            id=policy.id,
            name=policy.name,
            description=policy.description,
            category=policy.category,
            rules=policy.rules,
            active=policy.active,
            applies_to_use_cases=policy.applies_to_use_cases or [],
            hipaa_relevant=policy.hipaa_relevant,
            created_at=policy.created_at,
            watsonx_policy_id=policy.watsonx_policy_id
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process policy file: {str(e)}"
        )


async def scan_existing_decisions_for_compliance(
    policy_id: UUID,
    policy_rules: List[str],
    db: AsyncSession
):
    """
    Scan existing decisions against new policy rules
    Flags potential violations for review
    """
    try:
        # Get all active decisions from last 30 days
        result = await db.execute(
            select(Decision)
            .where(Decision.status.in_(["approved", "pending"]))
            .limit(100)
        )
        decisions = result.scalars().all()
        
        violations_found = 0
        
        for decision in decisions:
            # Simple keyword matching for compliance check
            decision_text = f"{decision.use_case} {decision.rationale or ''} {str(decision.factors or '')}"
            
            # Check each rule
            potential_violations = []
            for rule in policy_rules:
                # Extract keywords from rule (simple word matching)
                rule_keywords = [word.lower() for word in rule.split() if len(word) > 4]
                
                # Check if any prohibited terms found
                if any(keyword in decision_text.lower() for keyword in rule_keywords[:3]):
                    potential_violations.append(rule)
            
            # If violations found, log to audit
            if potential_violations and len(potential_violations) >= 2:
                violations_found += 1
                
                await watsonx_service.track_policy_violation(
                    decision_id=str(decision.id),
                    policy_id=str(policy_id),
                    violation_type="potential_non_compliance",
                    severity="medium",
                    details={
                        "decision_use_case": decision.use_case,
                        "matching_rules": potential_violations[:3],
                        "auto_detected": True,
                        "requires_human_review": True
                    }
                )
        
        print(f"Compliance scan complete: {violations_found} potential violations found across {len(decisions)} decisions")
        
    except Exception as e:
        print(f"Error during compliance scan: {str(e)}")


@router.get("/{policy_id}", response_model=schemas.PolicyResponse)
async def get_policy(policy_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get policy by ID"""
    result = await db.execute(select(Policy).where(Policy.id == policy_id))
    policy = result.scalar_one_or_none()
    
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    
    return schemas.PolicyResponse(
        id=policy.id,
        name=policy.name,
        description=policy.description,
        category=policy.category,
        rules=policy.rules,
        active=policy.active,
        applies_to_use_cases=policy.applies_to_use_cases or [],
        hipaa_relevant=policy.hipaa_relevant,
        created_at=policy.created_at,
        watsonx_policy_id=policy.watsonx_policy_id
    )


@router.get("/", response_model=list[schemas.PolicyResponse])
async def list_policies(
    active_only: bool = True,
    db: AsyncSession = Depends(get_db)
):
    """List all policies"""
    query = select(Policy)
    if active_only:
        query = query.where(Policy.active == True)
    
    result = await db.execute(query)
    policies = result.scalars().all()
    
    return [
        schemas.PolicyResponse(
            id=p.id,
            name=p.name,
            description=p.description,
            category=p.category,
            rules=p.rules,
            active=p.active,
            applies_to_use_cases=p.applies_to_use_cases or [],
            hipaa_relevant=p.hipaa_relevant,
            created_at=p.created_at,
            watsonx_policy_id=p.watsonx_policy_id
        )
        for p in policies
    ]


@router.patch("/{policy_id}/activate")
async def toggle_policy(policy_id: UUID, active: bool, db: AsyncSession = Depends(get_db)):
    """Activate or deactivate policy"""
    result = await db.execute(select(Policy).where(Policy.id == policy_id))
    policy = result.scalar_one_or_none()
    
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    
    policy.active = active
    await db.commit()
    
    return {"id": str(policy_id), "active": active}
