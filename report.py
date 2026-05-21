from fpdf import FPDF
import os

def generate_report(metadata, out_dir='reports'):
    os.makedirs(out_dir, exist_ok=True)
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font('Arial', 'B', 16)
    pdf.cell(0, 10, 'VitalSense Health Report', ln=1)
    pdf.set_font('Arial', '', 12)
    pdf.ln(4)
    pdf.cell(0,8, f"Timestamp: {metadata.get('timestamp','-')}", ln=1)
    pdf.cell(0,8, f"Dominant Emotion: {metadata.get('emotion','-')} (conf {metadata.get('emotion_confidence',0):.2f})", ln=1)
    pdf.cell(0,8, f"Average BPM: {metadata.get('bpm', '--')}", ln=1)
    pdf.cell(0,8, f"Fatigue Level: {metadata.get('fatigue_level','--')}", ln=1)
    pdf.cell(0,8, f"Stress Level: {metadata.get('stress_level','--')}", ln=1)
    pdf.cell(0,8, f"Wellness Score: {metadata.get('wellness','--')}", ln=1)
    pdf.ln(6)
    pdf.multi_cell(0,6, 'Recommendations:\n- If fatigue or stress levels are high, take a break and consult a healthcare professional.\n- For persistent high heart rate, seek medical advice.')
    out_path = os.path.join(out_dir, 'vitalsense_report.pdf')
    pdf.output(out_path)
    return out_path
