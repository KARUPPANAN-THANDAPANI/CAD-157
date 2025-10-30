# Add more medical conditions and better analysis
MEDICAL_CONDITIONS = {
    "pneumonia": {
        "keywords": ["pneumonia", "consolidation", "lung infection", "infiltrate"],
        "patient_summary": "Your chest X-ray shows signs of a lung infection (pneumonia). The white cloudy areas indicate inflammation in your lung tissue, which explains your cough and breathing difficulties.",
        "technical_findings": "Airspace consolidation with air bronchograms in the right lower lobe",
        "recommendations": "Complete the full course of prescribed antibiotics, drink plenty of fluids, and get adequate rest. Follow up with your doctor in 2-3 days."
    },
    "tuberculosis": {
        "keywords": ["tb", "tuberculosis", "mycobacterium", "cavitation"],
        "patient_summary": "The X-ray shows patterns that may suggest tuberculosis infection. This appears as specific shadows primarily in the upper parts of your lungs.",
        "technical_findings": "Bilateral upper lobe infiltrates with cavitation and fibrosis",
        "recommendations": "Urgent consultation with infectious disease specialist required. Please wear a mask in public spaces and avoid close contact until evaluation is complete."
    },
    "heart_failure": {
        "keywords": ["cardiomegaly", "heart failure", "chf", "congestion"],
        "patient_summary": "The X-ray shows an enlarged heart shadow and fluid in your lungs, which may indicate heart failure. This can cause shortness of breath and fatigue.",
        "technical_findings": "Cardiomegaly with cephalization of pulmonary vessels and pleural effusions",
        "recommendations": "Cardiology consultation recommended. Monitor your weight daily and limit salt intake."
    }
}