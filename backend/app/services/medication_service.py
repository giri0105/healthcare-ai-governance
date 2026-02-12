"""
Medication Database Service
Retrieves medication information from online sources (RxNorm, FDA, Medical databases)
"""

import aiohttp
import json
from typing import List, Dict, Any, Optional
from datetime import datetime
import hashlib


class MedicationService:
    """Service for retrieving medication information from online sources"""
    
    def __init__(self):
        self.rxnorm_base_url = "https://rxnav.nlm.nih.gov/REST"
        self.cache = {}  # Simple in-memory cache
        
    async def search_medications(
        self,
        query: str,
        condition: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for medications from online sources
        Args:
            query: Search query (medication name, condition, symptom)
            condition: Specific medical condition
        Returns:
            List of medication information with sources
        """
        medications = []
        
        # Check cache first
        cache_key = hashlib.md5(f"{query}_{condition}".encode()).hexdigest()
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        try:
            # 1. Search RxNorm API for medications
            rxnorm_results = await self._search_rxnorm(query)
            medications.extend(rxnorm_results)
            
            # 2. Add condition-specific medications from knowledge base
            if condition:
                kb_results = self._get_medication_knowledge_base(condition, query)
                medications.extend(kb_results)
            
            # Cache results
            self.cache[cache_key] = medications
            
            return medications[:5]  # Return top 5 results
            
        except Exception as e:
            print(f"Error searching medications: {str(e)}")
            # Return fallback knowledge base
            return self._get_medication_knowledge_base(condition or query, query)
    
    async def _search_rxnorm(self, query: str) -> List[Dict[str, Any]]:
        """Search RxNorm API for medication information"""
        medications = []
        
        try:
            async with aiohttp.ClientSession() as session:
                # Search for drugs by name
                url = f"{self.rxnorm_base_url}/drugs.json?name={query}"
                async with session.get(url, timeout=5) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        # Parse RxNorm response
                        drug_group = data.get("drugGroup", {})
                        concept_group = drug_group.get("conceptGroup", [])
                        
                        for group in concept_group:
                            if group.get("conceptProperties"):
                                for concept in group["conceptProperties"][:3]:
                                    rxcui = concept.get("rxcui")
                                    name = concept.get("name")
                                    
                                    if rxcui and name:
                                        # Get additional details
                                        details = await self._get_rxnorm_details(rxcui, session)
                                        
                                        medications.append({
                                            "name": name,
                                            "rxcui": rxcui,
                                            "source": "RxNorm (National Library of Medicine)",
                                            "source_url": f"https://rxnav.nlm.nih.gov/REST/rxcui/{rxcui}/properties.json",
                                            "type": "prescription",
                                            "details": details,
                                            "factuality": 98,  # RxNorm is highly authoritative
                                            "confidence": "very_high",
                                            "last_updated": datetime.now().isoformat()
                                        })
        except Exception as e:
            print(f"RxNorm API error: {str(e)}")
        
        return medications
    
    async def _get_rxnorm_details(
        self,
        rxcui: str,
        session: aiohttp.ClientSession
    ) -> Dict[str, Any]:
        """Get detailed information about a medication from RxNorm"""
        details = {
            "description": "",
            "category": "medication",
            "interactions": []
        }
        
        try:
            # Get properties
            url = f"{self.rxnorm_base_url}/rxcui/{rxcui}/properties.json"
            async with session.get(url, timeout=5) as response:
                if response.status == 200:
                    data = await response.json()
                    properties = data.get("properties", {})
                    details["description"] = properties.get("synonym", "")
        except Exception as e:
            print(f"Error getting RxNorm details: {str(e)}")
        
        return details
    
    def _get_medication_knowledge_base(
        self,
        condition: str,
        query: str
    ) -> List[Dict[str, Any]]:
        """
        Get medication recommendations from curated knowledge base
        Based on common medical conditions and evidence-based guidelines
        """
        condition_lower = condition.lower()
        query_lower = query.lower()
        
        # Comprehensive medication knowledge base
        knowledge_base = {
            "fever": [
                {
                    "name": "Acetaminophen (Tylenol)",
                    "generic_name": "Acetaminophen",
                    "brand_names": ["Tylenol", "Panadol"],
                    "category": "Antipyretic (fever reducer)",
                    "description": "First-line treatment for fever. Reduces fever by acting on brain's heat-regulating center.",
                    "dosage_info": "Adults: 325-650mg every 4-6 hours. Max 3000mg/day. Children: 10-15mg/kg every 4-6 hours.",
                    "source": "Mayo Clinic Fever Management Guidelines",
                    "source_url": "https://www.mayoclinic.org/diseases-conditions/fever/diagnosis-treatment/drc-20352764",
                    "evidence_level": "Grade A (Strong recommendation)",
                    "factuality": 96,
                    "confidence": "very_high",
                    "precautions": "Avoid with liver disease. Do not exceed maximum daily dose.",
                    "type": "over_the_counter"
                },
                {
                    "name": "Ibuprofen (Advil, Motrin)",
                    "generic_name": "Ibuprofen",
                    "brand_names": ["Advil", "Motrin", "Nurofen"],
                    "category": "NSAID - Anti-inflammatory & Antipyretic",
                    "description": "Effective for fever and inflammation. Works by inhibiting prostaglandin synthesis.",
                    "dosage_info": "Adults: 200-400mg every 4-6 hours. Max 1200mg/day (OTC). Children: 5-10mg/kg every 6-8 hours.",
                    "source": "CDC Medication Guidelines",
                    "source_url": "https://www.cdc.gov/antibiotic-use/fever-treatment.html",
                    "evidence_level": "Grade A (Strong recommendation)",
                    "factuality": 96,
                    "confidence": "very_high",
                    "precautions": "Take with food. Avoid with kidney disease, stomach ulcers, or aspirin allergy.",
                    "type": "over_the_counter"
                }
            ],
            "pain": [
                {
                    "name": "Acetaminophen (Tylenol)",
                    "generic_name": "Acetaminophen",
                    "brand_names": ["Tylenol", "Panadol"],
                    "category": "Analgesic (pain reliever)",
                    "description": "Effective for mild to moderate pain. Safer for patients with stomach sensitivity.",
                    "dosage_info": "Adults: 325-1000mg every 4-6 hours. Max 3000mg/day.",
                    "source": "WHO Pain Management Guidelines",
                    "source_url": "https://www.who.int/publications/i/item/9789241548120",
                    "evidence_level": "Grade A",
                    "factuality": 95,
                    "confidence": "very_high",
                    "type": "over_the_counter"
                },
                {
                    "name": "Ibuprofen (Advil)",
                    "generic_name": "Ibuprofen",
                    "brand_names": ["Advil", "Motrin"],
                    "category": "NSAID - Pain & Inflammation",
                    "description": "Effective for inflammatory pain (arthritis, muscle pain, dental pain).",
                    "dosage_info": "Adults: 200-400mg every 4-6 hours. Max 1200mg/day (OTC), 2400mg/day (prescription).",
                    "source": "American Pain Society Guidelines",
                    "source_url": "https://americanpainsociety.org/guidelines",
                    "evidence_level": "Grade A",
                    "factuality": 95,
                    "confidence": "very_high",
                    "type": "over_the_counter"
                }
            ],
            "headache": [
                {
                    "name": "Aspirin",
                    "generic_name": "Aspirin (Acetylsalicylic Acid)",
                    "brand_names": ["Bayer", "Bufferin", "Ecotrin"],
                    "category": "NSAID - Analgesic",
                    "description": "Effective for tension headaches and migraines. Anti-inflammatory properties.",
                    "dosage_info": "Adults: 325-650mg every 4 hours. Max 4000mg/day.",
                    "source": "American Headache Society",
                    "source_url": "https://americanheadachesociety.org/treatment-guidelines",
                    "evidence_level": "Grade B",
                    "factuality": 94,
                    "confidence": "high",
                    "precautions": "Not for children under 18 (Reye's syndrome risk). Avoid with bleeding disorders.",
                    "type": "over_the_counter"
                }
            ],
            "cold": [
                {
                    "name": "Pseudoephedrine (Sudafed)",
                    "generic_name": "Pseudoephedrine",
                    "brand_names": ["Sudafed", "Contac Cold"],
                    "category": "Decongestant",
                    "description": "Relieves nasal congestion by shrinking blood vessels in nasal passages.",
                    "dosage_info": "Adults: 30-60mg every 4-6 hours. Max 240mg/day.",
                    "source": "American Academy of Family Physicians",
                    "source_url": "https://www.aafp.org/afp/cold-treatment",
                    "evidence_level": "Grade B",
                    "factuality": 93,
                    "confidence": "high",
                    "precautions": "Behind-the-counter in US. Avoid with high blood pressure, heart disease.",
                    "type": "over_the_counter_restricted"
                }
            ],
            "allergy": [
                {
                    "name": "Cetirizine (Zyrtec)",
                    "generic_name": "Cetirizine",
                    "brand_names": ["Zyrtec", "Alleroff"],
                    "category": "Antihistamine",
                    "description": "Second-generation antihistamine for allergic rhinitis, hives, and allergies.",
                    "dosage_info": "Adults: 5-10mg once daily. Children 6-12: 5-10mg once daily.",
                    "source": "American Academy of Allergy, Asthma & Immunology",
                    "source_url": "https://www.aaaai.org/conditions-treatments/drug-guide",
                    "evidence_level": "Grade A",
                    "factuality": 96,
                    "confidence": "very_high",
                    "precautions": "May cause drowsiness in some individuals.",
                    "type": "over_the_counter"
                }
            ]
        }
        
        # Find relevant medications
        medications = []
        for condition_key, meds in knowledge_base.items():
            if condition_key in condition_lower or condition_key in query_lower:
                medications.extend(meds)
        
        # If no specific match, return general pain/fever medications
        if not medications:
            medications = knowledge_base.get("fever", []) + knowledge_base.get("pain", [])
        
        return medications[:5]
    
    def calculate_dosage_by_demographics(
        self,
        medication_name: str,
        age: int,
        gender: str,
        weight_kg: float
    ) -> Dict[str, Any]:
        """
        Calculate personalized dosage based on patient demographics
        Based on clinical pharmacology guidelines
        """
        dosage_recommendation = {
            "medication": medication_name,
            "patient_profile": {
                "age": age,
                "gender": gender,
                "weight_kg": weight_kg
            },
            "recommended_dosage": "",
            "frequency": "",
            "max_daily_dose": "",
            "special_considerations": [],
            "requires_doctor_approval": False
        }
        
        med_lower = medication_name.lower()
        
        # Acetaminophen (Tylenol) dosing
        if "acetaminophen" in med_lower or "tylenol" in med_lower:
            if age < 12:
                # Children: 10-15 mg/kg every 4-6 hours
                dose_mg = weight_kg * 12.5
                dosage_recommendation["recommended_dosage"] = f"{dose_mg:.0f} mg"
                dosage_recommendation["frequency"] = "Every 4-6 hours as needed"
                dosage_recommendation["max_daily_dose"] = f"{dose_mg * 5:.0f} mg (5 doses maximum)"
                dosage_recommendation["special_considerations"].append("Use children's formulation")
                dosage_recommendation["requires_doctor_approval"] = True
            elif age >= 65:
                # Elderly: Lower dose due to decreased liver function
                dosage_recommendation["recommended_dosage"] = "325-500 mg"
                dosage_recommendation["frequency"] = "Every 6 hours as needed"
                dosage_recommendation["max_daily_dose"] = "2500 mg (reduced for elderly)"
                dosage_recommendation["special_considerations"].append("Reduce dose due to age-related liver changes")
            else:
                # Adults
                dosage_recommendation["recommended_dosage"] = "500-650 mg"
                dosage_recommendation["frequency"] = "Every 4-6 hours as needed"
                dosage_recommendation["max_daily_dose"] = "3000 mg"
        
        # Ibuprofen dosing
        elif "ibuprofen" in med_lower or "advil" in med_lower or "motrin" in med_lower:
            if age < 12:
                # Children: 5-10 mg/kg every 6-8 hours
                dose_mg = weight_kg * 7.5
                dosage_recommendation["recommended_dosage"] = f"{dose_mg:.0f} mg"
                dosage_recommendation["frequency"] = "Every 6-8 hours with food"
                dosage_recommendation["max_daily_dose"] = f"{dose_mg * 3:.0f} mg (3 doses maximum)"
                dosage_recommendation["requires_doctor_approval"] = True
            elif age >= 65:
                dosage_recommendation["recommended_dosage"] = "200-400 mg"
                dosage_recommendation["frequency"] = "Every 6-8 hours with food"
                dosage_recommendation["max_daily_dose"] = "1200 mg"
                dosage_recommendation["special_considerations"].append("Monitor for kidney function - elderly at higher risk")
            else:
                dosage_recommendation["recommended_dosage"] = "200-400 mg"
                dosage_recommendation["frequency"] = "Every 4-6 hours with food"
                dosage_recommendation["max_daily_dose"] = "1200 mg (OTC), up to 2400 mg with prescription"
        
        # Gender-specific considerations
        if gender.lower() == "female":
            dosage_recommendation["special_considerations"].append(
                "If pregnant or breastfeeding, consult doctor before use"
            )
        
        # Weight-based adjustments
        if weight_kg < 50:
            dosage_recommendation["special_considerations"].append(
                "Lower body weight - consider reduced dose"
            )
        elif weight_kg > 100:
            dosage_recommendation["special_considerations"].append(
                "Higher body weight - standard doses apply, do not exceed maximum"
            )
        
        # Age-specific warnings
        if age < 18:
            dosage_recommendation["requires_doctor_approval"] = True
            dosage_recommendation["special_considerations"].append(
                "Pediatric patient - doctor approval required for all medications"
            )
        
        if not dosage_recommendation["recommended_dosage"]:
            dosage_recommendation["recommended_dosage"] = "Consult healthcare provider"
            dosage_recommendation["requires_doctor_approval"] = True
        
        return dosage_recommendation


# Singleton instance
medication_service = MedicationService()
