from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

def build_pdf_report(df, metrics, threshold_mm):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = [
        Paragraph("MineGuard AI — Monitoring Summary", styles["Title"]),
        Paragraph("SIH26025 | Demonstration prototype; not a certified safety instrument.", styles["BodyText"]),
        Spacer(1, 14),
        Paragraph(f"Fixed displacement threshold: {threshold_mm:.2f} mm", styles["Heading2"]),
        Paragraph(f"Observations processed: {len(df)}", styles["BodyText"]),
        Paragraph(f"Latest displacement: {df['displacement_mm'].iloc[-1]:.2f} mm" if len(df) else "No observations", styles["BodyText"]),
        Paragraph(f"Latest alert: {df['alert_level'].iloc[-1]}" if len(df) else "", styles["BodyText"]),
        Spacer(1, 12),
        Paragraph("Evaluation (threshold-crossing episodes are proxy events)", styles["Heading2"]),
    ]
    data = [
        ["Metric", "Result"],
        ["Detection rate", f"{metrics.get('detection_rate_pct', 0):.1f}%"],
        ["Mean warning lead time", "N/A" if metrics.get("mean_lead_time_hours") is None else f"{metrics['mean_lead_time_hours']:.1f} hours"],
        ["False alarm episodes per month", f"{metrics.get('false_alarms_per_month', 0):.2f}"],
        ["Proxy event episodes", str(metrics.get("event_count", 0))],
    ]
    table = Table(data, hAlign="LEFT")
    table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#243447")),
                               ("TEXTCOLOR",(0,0),(-1,0),colors.white),
                               ("GRID",(0,0),(-1,-1),0.5,colors.grey),
                               ("PADDING",(0,0),(-1,-1),7)]))
    story += [table, Spacer(1, 14),
              Paragraph("Caution: synthetic data and proxy-event metrics cannot establish real-world predictive performance. Validate against verified site events and expert-approved thresholds.", styles["BodyText"])]
    doc.build(story)
    return buffer.getvalue()
