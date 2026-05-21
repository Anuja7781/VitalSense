# Enhanced Report Generation Module
from fpdf import FPDF
from datetime import datetime
import json
import csv
import os
import unicodedata
from config import REPORTS_DIR

class ReportGenerator:
    """Generate health reports in multiple formats"""
    
    @staticmethod
    def _latin1_text(text):
        if text is None:
            return ''
        if not isinstance(text, str):
            text = str(text)
        normalized = unicodedata.normalize('NFKD', text)
        return normalized.encode('latin-1', 'replace').decode('latin-1')

    @staticmethod
    def generate_pdf(session_data, metadata, analytics_data, output_path=None):
        """Generate comprehensive PDF report"""
        if output_path is None:
            output_path = os.path.join(REPORTS_DIR, f'VitalSense_Report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf')
        
        pdf = FPDF()
        pdf.add_page()
        
        # Header
        pdf.set_font('Arial', 'B', 20)
        pdf.cell(0, 10, ReportGenerator._latin1_text('VitalSense Health Report'), ln=1, align='C')
        
        pdf.set_font('Arial', '', 10)
        pdf.cell(0, 8, ReportGenerator._latin1_text(f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}'), ln=1, align='C')
        pdf.ln(5)
        
        # Session Summary
        pdf.set_font('Arial', 'B', 14)
        pdf.cell(0, 8, ReportGenerator._latin1_text('Session Summary'), ln=1, border=1, fill=True)
        pdf.set_font('Arial', '', 10)
        
        if session_data:
            pdf.multi_cell(0, 6, ReportGenerator._latin1_text(f"""
Duration: {session_data.get('duration_seconds', '--')} seconds
User: {session_data.get('user_name', 'Anonymous')}
Wellness Score: {session_data.get('wellness_score', '--')}/100
            """))
        pdf.ln(3)
        
        # Vital Statistics
        pdf.set_font('Arial', 'B', 14)
        pdf.cell(0, 8, ReportGenerator._latin1_text('Vital Statistics'), ln=1, border=1, fill=True)
        pdf.set_font('Arial', '', 10)
        
        if analytics_data:
            pdf.multi_cell(0, 6, ReportGenerator._latin1_text(f"""
Heart Rate:
  - Average: {analytics_data.get('avg_bpm', '--')} bpm
  - Min: {analytics_data.get('min_bpm', '--')} bpm
  - Max: {analytics_data.get('max_bpm', '--')} bpm
  - HRV (RMSSD): {analytics_data.get('hrv', '--'):.2f} ms

Stress Level:
  - Average: {analytics_data.get('avg_stress', '--'):.2f}
  - Maximum: {analytics_data.get('max_stress', '--'):.2f}

Fatigue:
  - Average: {analytics_data.get('avg_fatigue', '--'):.2%}
  - Maximum: {analytics_data.get('max_fatigue', '--'):.2%}
            """))
        pdf.ln(3)
        
        # Insights
        pdf.set_font('Arial', 'B', 14)
        pdf.cell(0, 8, ReportGenerator._latin1_text('Health Insights'), ln=1, border=1, fill=True)
        pdf.set_font('Arial', '', 10)
        
        if metadata.get('insights'):
            for insight in metadata['insights']:
                pdf.multi_cell(0, 6, ReportGenerator._latin1_text(f"- {insight}"))
        pdf.ln(3)
        
        # Recommendations
        pdf.set_font('Arial', 'B', 14)
        pdf.cell(0, 8, ReportGenerator._latin1_text('Recommendations'), ln=1, border=1, fill=True)
        pdf.set_font('Arial', '', 10)
        
        recommendations = [
            'Maintain regular monitoring for better insights',
            'Practice relaxation techniques if stress levels are high',
            'Ensure adequate sleep and hydration',
            'Consult healthcare professional for persistent concerns'
        ]
        
        for rec in recommendations:
            pdf.multi_cell(0, 6, ReportGenerator._latin1_text(f'- {rec}'))
        
        pdf.ln(5)
        pdf.set_font('Arial', 'I', 8)
        pdf.cell(0, 8, ReportGenerator._latin1_text('Disclaimer: This report is for wellness tracking only and not a medical diagnosis.'), 
                 align='C', ln=1)
        
        pdf.output(output_path)
        return output_path
    
    @staticmethod
    def generate_csv(metrics_list, output_path=None):
        """Generate CSV export"""
        if output_path is None:
            output_path = os.path.join(REPORTS_DIR, f'VitalSense_Metrics_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv')
        
        if not metrics_list:
            return None
        
        fieldnames = [
            'timestamp', 'heart_rate', 'emotion', 'emotion_confidence',
            'fatigue_level', 'stress_level', 'stress_score', 'wellness_score', 'blink_rate'
        ]
        
        with open(output_path, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(metrics_list)
        
        return output_path
    
    @staticmethod
    def generate_json(session_data, analytics_data, output_path=None):
        """Generate JSON export"""
        if output_path is None:
            output_path = os.path.join(REPORTS_DIR, f'VitalSense_Data_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json')
        
        report_data = {
            'timestamp': datetime.now().isoformat(),
            'session': session_data,
            'analytics': analytics_data
        }
        
        with open(output_path, 'w') as f:
            json.dump(report_data, f, indent=2, default=str)
        
        return output_path

# Helper functions
def generate_report(metadata):
    """Quick report generation (maintains backward compatibility)"""
    return ReportGenerator.generate_pdf({}, metadata, {})

# Global report generator instance
report_gen = ReportGenerator()
