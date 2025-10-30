from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List, Optional
import json
import os
from datetime import datetime

router = APIRouter(prefix="/api/v1", tags=["advanced"])

# Enhanced medical conditions with more details
ENHANCED_CONDITIONS = {
    "pneumonia": {
        "severity_levels": ["mild", "moderate", "severe"],
        "risk_factors": ["age", "smoking", "compromised_immune_system"],
        "urgency": "medium"
    },
    "tuberculosis": {
        "severity_levels": ["latent", "active"],
        "risk_factors": ["close_contact", "hiv", "malnutrition"],
        "urgency": "high"
    },
    "heart_failure": {
        "severity_levels": ["stage_a", "stage_b", "stage_c", "stage_d"],
        "risk_factors": ["hypertension", "diabetes", "coronary_artery_disease"],
        "urgency": "high"
    }
}

@router.get("/conditions/enhanced")
async def get_enhanced_conditions():
    """Get enhanced medical condition information"""
    return {
        "conditions": ENHANCED_CONDITIONS,
        "last_updated": datetime.now().isoformat()
    }

@router.get("/reports/search")
async def search_reports(
    condition: Optional[str] = Query(None),
    date_from: Optional[str] = Query(None),
    date_to: Optional[str] = Query(None),
    api_key: Optional[str] = Query(None)
):
    """Search reports by condition and date range"""
    # Verify API key if provided
    if api_key and api_key != "sih-2025-radiology-demo":
        raise HTTPException(status_code=401, detail="Invalid API key")
    
    try:
        # Load reports from history
        if os.path.exists("generated_reports.json"):
            with open("generated_reports.json", 'r') as f:
                reports = json.load(f)
        else:
            reports = []
        
        # Filter reports
        filtered_reports = []
        for report in reports:
            matches_condition = True
            matches_date = True
            
            # Filter by condition
            if condition and report.get('detected_condition') != condition:
                matches_condition = False
            
            # Filter by date range
            if date_from or date_to:
                report_date = datetime.fromisoformat(report.get('timestamp', ''))
                if date_from:
                    from_date = datetime.fromisoformat(date_from)
                    if report_date < from_date:
                        matches_date = False
                if date_to:
                    to_date = datetime.fromisoformat(date_to)
                    if report_date > to_date:
                        matches_date = False
            
            if matches_condition and matches_date:
                filtered_reports.append(report)
        
        return {
            "total_found": len(filtered_reports),
            "search_criteria": {
                "condition": condition,
                "date_from": date_from,
                "date_to": date_to
            },
            "reports": filtered_reports[-20:]  # Last 20 matches
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search error: {str(e)}")

@router.get("/analytics/daily")
async def get_daily_analytics(api_key: Optional[str] = Query(None)):
    """Get daily analytics of report generation"""
    if api_key and api_key != "sih-2025-radiology-demo":
        raise HTTPException(status_code=401, detail="Invalid API key")
    
    try:
        if os.path.exists("generated_reports.json"):
            with open("generated_reports.json", 'r') as f:
                reports = json.load(f)
        else:
            reports = []
        
        # Group by date
        daily_stats = {}
        for report in reports:
            date = report.get('timestamp', '')[:10]  # Get YYYY-MM-DD
            if date not in daily_stats:
                daily_stats[date] = {
                    "total_reports": 0,
                    "conditions": {}
                }
            
            daily_stats[date]["total_reports"] += 1
            
            condition = report.get('detected_condition', 'unknown')
            daily_stats[date]["conditions"][condition] = daily_stats[date]["conditions"].get(condition, 0) + 1
        
        return {
            "analytics_period": "daily",
            "total_days": len(daily_stats),
            "daily_statistics": daily_stats
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analytics error: {str(e)}")

@router.post("/reports/batch")
async def batch_operations(
    operations: List[str],
    api_key: Optional[str] = Query(None)
):
    """Perform batch operations on reports"""
    if api_key and api_key != "sih-2025-radiology-demo":
        raise HTTPException(status_code=401, detail="Invalid API key")
    
    # This is a simplified batch operation handler
    results = []
    for operation in operations:
        if operation == "refresh_cache":
            results.append({"operation": operation, "status": "completed"})
        elif operation == "update_statistics":
            results.append({"operation": operation, "status": "completed"})
        else:
            results.append({"operation": operation, "status": "unknown_operation"})
    
    return {
        "batch_id": f"batch_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        "operations_processed": len(operations),
        "results": results
    }