import 'package:flutter/material.dart';

void main() {
  runApp(const MedicalAssistantApp());
}

class MedicalAssistantApp extends StatelessWidget {
  const MedicalAssistantApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Medical AI Assistant',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(
          seedColor: const Color(0xFF1976D2),
          brightness: Brightness.light,
        ),
        useMaterial3: true,
      ),
      home: const MedicalReportScreen(),
      debugShowCheckedModeBanner: false,
    );
  }
}

class MedicalReportScreen extends StatefulWidget {
  const MedicalReportScreen({super.key});

  @override
  State<MedicalReportScreen> createState() => _MedicalReportScreenState();
}

class _MedicalReportScreenState extends State<MedicalReportScreen> {
  final TextEditingController _symptomsController = TextEditingController();
  final TextEditingController _findingsController = TextEditingController();
  
  bool _isAnalyzing = false;
  MedicalReport? _currentReport;
  final List<MedicalReport> _reportHistory = [];

  // Enhanced medical knowledge base
  final Map<String, MedicalCondition> _conditions = {
    'Pneumonia': const MedicalCondition(
      name: 'Pneumonia',
      patientExplanation: 'The chest X-ray reveals signs of a lung infection. Areas of increased density (whitish patches) indicate inflammation and fluid accumulation in the lung tissue, which typically causes symptoms like cough, fever, and breathing difficulties.',
      technicalFindings: 'Airspace consolidation with air bronchograms in the right lower lobe, increased interstitial markings, possible pleural effusion',
      recommendations: '''1. Complete prescribed antibiotic course (usually 7-10 days)
2. Maintain adequate hydration
3. Get plenty of rest
4. Use fever-reducers as needed
5. Follow up with your doctor in 2-3 days for reassessment
6. Seek emergency care if breathing difficulties worsen''',
      severity: 'Moderate',
      confidence: 0.87,
      color: Colors.orange,
      icon: Icons.coronavirus,
    ),
    'Heart Failure': const MedicalCondition(
      name: 'Congestive Heart Failure',
      patientExplanation: 'The X-ray shows an enlarged heart shadow and evidence of fluid accumulation in the lungs. These findings suggest the heart may not be pumping blood as effectively as it should, which can lead to symptoms like shortness of breath, fatigue, and swelling.',
      technicalFindings: 'Cardiomegaly (enlarged heart), cephalization of pulmonary vessels, Kerley B lines, pleural effusions, pulmonary edema',
      recommendations: '''1. Cardiology consultation within 1 week
2. Limit daily fluid intake as directed
3. Strict sodium restriction
4. Daily weight monitoring
5. Take prescribed medications regularly
6. Elevate legs when sitting
7. Emergency evaluation if sudden weight gain or worsening breathlessness''',
      severity: 'Serious',
      confidence: 0.79,
      color: Colors.red,
      icon: Icons.heart_broken,
    ),
    'Tuberculosis': const MedicalCondition(
      name: 'Tuberculosis',
      patientExplanation: 'The X-ray shows characteristic patterns that may indicate tuberculosis infection. These typically appear as specific shadows and cavities primarily in the upper portions of the lungs, which is the most common location for this type of infection.',
      technicalFindings: 'Bilateral upper lobe infiltrates with cavitation, fibrotic changes, lymph node enlargement, possible pleural involvement',
      recommendations: '''1. Urgent infectious disease specialist consultation
2. Respiratory isolation until evaluation complete
3. Specific multi-drug antibiotic regimen
4. Close monitoring for medication side effects
5. Contact tracing for exposed individuals
6. Follow-up imaging in 2-3 months''',
      severity: 'Serious',
      confidence: 0.83,
      color: Colors.brown,
      icon: Icons.warning, // Replaced biohazard with warning
    ),
    'Pleural Effusion': const MedicalCondition(
      name: 'Pleural Effusion',
      patientExplanation: 'The X-ray reveals fluid accumulation in the space surrounding your lungs (pleural space). This fluid can compress the lung tissue and cause breathing discomfort or pain. The underlying cause needs to be determined.',
      technicalFindings: 'Blunting of costophrenic angles, meniscus sign, homogeneous density in dependent portions, possible mediastinal shift if large',
      recommendations: '''1. Diagnostic thoracentesis (fluid sampling)
2. Treatment of underlying cause (infection, heart failure, etc.)
3. Monitor respiratory status closely
4. Consider drainage if symptomatic
5. Follow-up imaging after treatment
6. Avoid strenuous activity''',
      severity: 'Moderate',
      confidence: 0.89,
      color: Colors.blue,
      icon: Icons.water_drop,
    ),
    'Lung Cancer': const MedicalCondition(
      name: 'Suspicious Lung Mass',
      patientExplanation: 'The X-ray shows a concerning shadow or mass in the lung that requires further evaluation. While many lung abnormalities are benign, this finding needs careful assessment to rule out serious conditions.',
      technicalFindings: 'Solitary pulmonary nodule/mass, spiculated margins, possible lymphadenopathy, no cavitation seen',
      recommendations: '''1. Urgent CT scan of chest with contrast
2. Pulmonary specialist consultation
3. Possible biopsy procedure
4. Smoking cessation if applicable
5. Close imaging follow-up
6. Consider PET scan for staging if confirmed''',
      severity: 'Critical',
      confidence: 0.75,
      color: Colors.purple,
      icon: Icons.warning_amber,
    ),
    'Normal': const MedicalCondition(
      name: 'Normal Chest X-Ray',
      patientExplanation: 'Your chest X-ray appears completely normal. The lung fields are clear, the heart size is within normal limits, and there are no signs of infection, fluid, or other abnormalities. This is reassuring news.',
      technicalFindings: 'Normal cardiomediastinal silhouette, clear lung fields, intact bony structures, no pleural abnormalities, no acute cardiopulmonary process',
      recommendations: '''1. Continue current health maintenance
2. The symptoms you're experiencing may have other causes
3. Follow up with your primary doctor as scheduled
4. Maintain healthy lifestyle habits
5. Return if symptoms persist or worsen''',
      severity: 'Normal',
      confidence: 0.94,
      color: Colors.green,
      icon: Icons.check_circle,
    ),
  };

  Future<void> _analyzeFindings() async {
    if (_findingsController.text.isEmpty) {
      _showMessage('Please enter clinical findings to analyze');
      return;
    }

    setState(() {
      _isAnalyzing = true;
      _currentReport = null;
    });

    // Simulate AI processing time
    await Future.delayed(const Duration(seconds: 2));

    try {
      final String findings = _findingsController.text.toLowerCase();
      final String symptoms = _symptomsController.text.toLowerCase();

      // AI analysis logic
      MedicalCondition detectedCondition = _conditions['Normal']!;
      double confidence = 0.9;

      // Enhanced pattern matching
      if (findings.contains('pneumonia') || 
          findings.contains('consolidation') || 
          (findings.contains('infection') && findings.contains('lung')) ||
          (symptoms.contains('fever') && symptoms.contains('cough') && symptoms.contains('productive'))) {
        detectedCondition = _conditions['Pneumonia']!;
        confidence = 0.87;
      } else if (findings.contains('heart failure') || 
                findings.contains('cardiomegaly') || 
                findings.contains('chf') ||
                (symptoms.contains('shortness of breath') && symptoms.contains('swelling') && symptoms.contains('fatigue'))) {
        detectedCondition = _conditions['Heart Failure']!;
        confidence = 0.79;
      } else if (findings.contains('tuberculosis') || 
                findings.contains('tb') || 
                findings.contains('cavitation') ||
                (symptoms.contains('night sweats') && symptoms.contains('weight loss') && symptoms.contains('chronic cough'))) {
        detectedCondition = _conditions['Tuberculosis']!;
        confidence = 0.83;
      } else if (findings.contains('effusion') || 
                findings.contains('fluid') || 
                findings.contains('blunting') ||
                (symptoms.contains('pleuritic') && symptoms.contains('breathless'))) {
        detectedCondition = _conditions['Pleural Effusion']!;
        confidence = 0.89;
      } else if (findings.contains('mass') || 
                findings.contains('nodule') || 
                findings.contains('suspicious') ||
                (symptoms.contains('hemoptysis') && symptoms.contains('weight loss'))) {
        detectedCondition = _conditions['Lung Cancer']!;
        confidence = 0.75;
      }

      final report = MedicalReport(
        condition: detectedCondition,
        confidence: confidence,
        timestamp: DateTime.now(),
        symptoms: symptoms,
        findings: findings,
      );

      setState(() {
        _currentReport = report;
        _reportHistory.insert(0, report);
        // Keep only last 10 reports
        if (_reportHistory.length > 10) {
          _reportHistory.removeLast();
        }
      });

    } catch (e) {
      _showMessage('Analysis error: $e');
    } finally {
      setState(() {
        _isAnalyzing = false;
      });
    }
  }

  void _showMessage(String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(message),
        behavior: SnackBarBehavior.floating,
        backgroundColor: Colors.blue.shade800,
      ),
    );
  }

  void _clearAll() {
    setState(() {
      _symptomsController.clear();
      _findingsController.clear();
      _currentReport = null;
    });
  }

  void _loadExample(String type) {
    final examples = {
      'pneumonia': {
        'symptoms': 'Fever, productive cough with green phlegm, chest pain, difficulty breathing',
        'findings': 'Right lower lobe consolidation with air bronchograms, suggestive of bacterial pneumonia'
      },
      'heart_failure': {
        'symptoms': 'Progressive shortness of breath, leg swelling, fatigue, difficulty lying flat',
        'findings': 'Cardiomegaly with pulmonary vascular congestion and small pleural effusions'
      },
      'tuberculosis': {
        'symptoms': 'Chronic cough, night sweats, weight loss, low-grade fever',
        'findings': 'Bilateral upper lobe cavitary lesions with fibrotic changes'
      },
      'normal': {
        'symptoms': 'Routine screening, no current symptoms',
        'findings': 'Clear lung fields, normal heart size, no acute abnormalities'
      },
    };

    setState(() {
      _symptomsController.text = examples[type]!['symptoms']!;
      _findingsController.text = examples[type]!['findings']!;
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Medical AI Assistant'),
        backgroundColor: Theme.of(context).colorScheme.primary,
        foregroundColor: Colors.white,
        elevation: 0,
        actions: [
          if (_reportHistory.isNotEmpty)
            IconButton(
              icon: const Icon(Icons.history),
              onPressed: () => _showHistoryDialog(),
              tooltip: 'Report History',
            ),
          IconButton(
            icon: const Icon(Icons.help_outline),
            onPressed: () => _showHelpDialog(),
            tooltip: 'Help',
          ),
          IconButton(
            icon: const Icon(Icons.clear_all),
            onPressed: _clearAll,
            tooltip: 'Clear All',
          ),
        ],
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Symptoms Input Card
            _buildInputCard(
              title: 'Patient Symptoms',
              hint: 'Fever, cough, shortness of breath, chest pain, fatigue, swelling...',
              controller: _symptomsController,
              icon: Icons.sick,
            ),

            const SizedBox(height: 16),

            // Findings Input Card
            _buildInputCard(
              title: 'Clinical Findings & X-Ray Observations',
              hint: 'Describe X-ray findings, test results, physical exam observations...',
              controller: _findingsController,
              icon: Icons.find_in_page,
              maxLines: 5,
            ),

            const SizedBox(height: 24),

            // Analyze Button
            SizedBox(
              width: double.infinity,
              child: FilledButton.icon(
                onPressed: _isAnalyzing ? null : _analyzeFindings,
                icon: _isAnalyzing
                    ? SizedBox(
                        width: 20,
                        height: 20,
                        child: CircularProgressIndicator(
                          strokeWidth: 2,
                          color: Colors.white,
                        ),
                      )
                    : const Icon(Icons.psychology),
                label: Text(
                  _isAnalyzing ? 'AI Analysis in Progress...' : 'Analyze with Medical AI',
                  style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w600),
                ),
                style: FilledButton.styleFrom(
                  padding: const EdgeInsets.symmetric(vertical: 16),
                  backgroundColor: Theme.of(context).colorScheme.primary,
                ),
              ),
            ),

            const SizedBox(height: 32),

            // Results Section
            if (_currentReport != null) _buildReportCard(),

            const SizedBox(height: 32),

            // Quick Examples Section
            _buildExamplesCard(),

            const SizedBox(height: 20),

            // Disclaimer
            Container(
              width: double.infinity,
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: Colors.grey.shade100,
                borderRadius: BorderRadius.circular(8),
              ),
              child: const Text(
                '⚠️ This is a demonstration tool for educational purposes. '
                'Always consult qualified healthcare professionals for medical diagnosis and treatment.',
                style: TextStyle(
                  fontSize: 12,
                  color: Colors.grey,
                ),
                textAlign: TextAlign.center,
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildInputCard({
    required String title,
    required String hint,
    required TextEditingController controller,
    required IconData icon,
    int maxLines = 3,
  }) {
    return Card(
      elevation: 2,
      child: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(icon, color: Theme.of(context).colorScheme.primary),
                const SizedBox(width: 12),
                Text(
                  title,
                  style: const TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 16),
            TextField(
              controller: controller,
              maxLines: maxLines,
              decoration: InputDecoration(
                hintText: hint,
                border: const OutlineInputBorder(),
                contentPadding: const EdgeInsets.all(16),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildReportCard() {
    final report = _currentReport!;
    final condition = report.condition;

    return Card(
      elevation: 4,
      color: condition.color.withAlpha(20),
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Header with condition and confidence
            Row(
              children: [
                Icon(condition.icon, color: condition.color, size: 32),
                const SizedBox(width: 16),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        condition.name,
                        style: TextStyle(
                          fontSize: 24,
                          fontWeight: FontWeight.bold,
                          color: condition.color,
                        ),
                      ),
                      const SizedBox(height: 4),
                      Text(
                        'AI Confidence: ${(report.confidence * 100).toStringAsFixed(1)}%',
                        style: const TextStyle(
                          fontSize: 14,
                          color: Colors.grey,
                        ),
                      ),
                    ],
                  ),
                ),
                Chip(
                  label: Text(
                    condition.severity,
                    style: const TextStyle(
                      color: Colors.white,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  backgroundColor: condition.color,
                ),
              ],
            ),

            const SizedBox(height: 24),

            // Patient Explanation
            _buildReportSection(
              title: 'Patient-Friendly Explanation',
              content: condition.patientExplanation,
              icon: Icons.person,
            ),

            const SizedBox(height: 20),

            // Technical Findings
            _buildReportSection(
              title: 'Technical Findings',
              content: condition.technicalFindings,
              icon: Icons.science,
            ),

            const SizedBox(height: 20),

            // Recommendations
            _buildReportSection(
              title: 'Clinical Recommendations',
              content: condition.recommendations,
              icon: Icons.recommend,
            ),

            const SizedBox(height: 16),

            // Timestamp
            Text(
              'Generated: ${_formatTimestamp(report.timestamp)}',
              style: const TextStyle(
                fontSize: 12,
                color: Colors.grey,
                fontStyle: FontStyle.italic,
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildReportSection({
    required String title,
    required String content,
    required IconData icon,
  }) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            Icon(icon, size: 20, color: Colors.blue.shade700),
            const SizedBox(width: 8),
            Text(
              title,
              style: const TextStyle(
                fontWeight: FontWeight.w600,
                fontSize: 16,
              ),
            ),
          ],
        ),
        const SizedBox(height: 8),
        Text(
          content,
          style: const TextStyle(fontSize: 14, height: 1.5),
        ),
      ],
    );
  }

  Widget _buildExamplesCard() {
    return Card(
      elevation: 2,
      child: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text(
              'Quick Examples',
              style: TextStyle(
                fontSize: 18,
                fontWeight: FontWeight.w600,
              ),
            ),
            const SizedBox(height: 12),
            const Text(
              'Try these example cases to see the AI in action:',
              style: TextStyle(color: Colors.grey),
            ),
            const SizedBox(height: 16),
            Wrap(
              spacing: 12,
              runSpacing: 12,
              children: [
                _buildExampleChip('Pneumonia Case', Icons.coronavirus, 'pneumonia'),
                _buildExampleChip('Heart Failure', Icons.heart_broken, 'heart_failure'),
                _buildExampleChip('Tuberculosis', Icons.warning, 'tuberculosis'),
                _buildExampleChip('Normal X-Ray', Icons.check_circle, 'normal'),
              ],
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildExampleChip(String label, IconData icon, String type) {
    return ActionChip(
      avatar: Icon(icon, size: 18),
      label: Text(label),
      onPressed: () => _loadExample(type),
      backgroundColor: Colors.blue.shade50,
      labelStyle: const TextStyle(fontWeight: FontWeight.w500),
    );
  }

  void _showHistoryDialog() {
    showDialog(
      context: context,
      builder: (context) => Dialog(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 500),
          child: Padding(
            padding: const EdgeInsets.all(20),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                const Text(
                  'Report History',
                  style: TextStyle(
                    fontSize: 20,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                const SizedBox(height: 16),
                _reportHistory.isEmpty
                    ? const Column(
                        children: [
                          Icon(Icons.history, size: 48, color: Colors.grey),
                          SizedBox(height: 16),
                          Text('No reports generated yet'),
                        ],
                      )
                    : SizedBox(
                        height: 300,
                        child: ListView.builder(
                          itemCount: _reportHistory.length,
                          itemBuilder: (context, index) {
                            final report = _reportHistory[index];
                            return Card(
                              margin: const EdgeInsets.only(bottom: 8),
                              child: ListTile(
                                leading: Icon(
                                  report.condition.icon,
                                  color: report.condition.color,
                                ),
                                title: Text(
                                  report.condition.name,
                                  style: TextStyle(
                                    fontWeight: FontWeight.w600,
                                    color: report.condition.color,
                                  ),
                                ),
                                subtitle: Text(
                                  '${(report.confidence * 100).toStringAsFixed(0)}% confidence',
                                ),
                                trailing: Text(_formatTimestamp(report.timestamp)),
                                onTap: () {
                                  setState(() {
                                    _currentReport = report;
                                  });
                                  Navigator.pop(context);
                                },
                              ),
                            );
                          },
                        ),
                      ),
                const SizedBox(height: 16),
                TextButton(
                  onPressed: () => Navigator.pop(context),
                  child: const Text('Close'),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  void _showHelpDialog() {
    showDialog(
      context: context,
      builder: (context) => const Dialog(
        child: Padding(
          padding: EdgeInsets.all(20),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                'How to Use This Tool',
                style: TextStyle(
                  fontSize: 20,
                  fontWeight: FontWeight.bold,
                ),
              ),
              SizedBox(height: 16),
              Text(
                'Medical AI Assistant provides preliminary analysis of clinical findings to support healthcare professionals.',
                style: TextStyle(fontSize: 14, height: 1.4),
              ),
              SizedBox(height: 16),
              Text(
                '📝 Step 1: Enter patient symptoms and clinical findings',
                style: TextStyle(fontWeight: FontWeight.w600),
              ),
              SizedBox(height: 8),
              Text(
                '💡 Step 2: Click "Analyze with Medical AI" for AI-powered analysis',
                style: TextStyle(fontWeight: FontWeight.w600),
              ),
              SizedBox(height: 8),
              Text(
                '📋 Step 3: Review the comprehensive medical report',
                style: TextStyle(fontWeight: FontWeight.w600),
              ),
              SizedBox(height: 8),
              Text(
                '🔄 Step 4: Use examples for testing different scenarios',
                style: TextStyle(fontWeight: FontWeight.w600),
              ),
              SizedBox(height: 16),
              Text(
                'Note: This tool is designed for educational and assistance purposes only. '
                'All findings should be verified by qualified medical professionals.',
                style: TextStyle(fontSize: 12, fontStyle: FontStyle.italic, color: Colors.grey),
              ),
              SizedBox(height: 16),
              Align(
                alignment: Alignment.centerRight,
                child: TextButton(
                  onPressed: null,
                  child: Text('Got It'),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  String _formatTimestamp(DateTime time) {
    final now = DateTime.now();
    final difference = now.difference(time);

    if (difference.inMinutes < 1) return 'Just now';
    if (difference.inMinutes < 60) return '${difference.inMinutes}m ago';
    if (difference.inHours < 24) return '${difference.inHours}h ago';
    if (difference.inDays == 1) return 'Yesterday';
    return '${difference.inDays}d ago';
  }
}

class MedicalCondition {
  final String name;
  final String patientExplanation;
  final String technicalFindings;
  final String recommendations;
  final String severity;
  final double confidence;
  final Color color;
  final IconData icon;

  const MedicalCondition({
    required this.name,
    required this.patientExplanation,
    required this.technicalFindings,
    required this.recommendations,
    required this.severity,
    required this.confidence,
    required this.color,
    required this.icon,
  });
}

class MedicalReport {
  final MedicalCondition condition;
  final double confidence;
  final DateTime timestamp;
  final String symptoms;
  final String findings;

  const MedicalReport({
    required this.condition,
    required this.confidence,
    required this.timestamp,
    required this.symptoms,
    required this.findings,
  });
}