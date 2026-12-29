from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image, KeepTogether
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.utils import ImageReader
from pathlib import Path

root = Path(__file__).resolve().parents[1]
out = root / 'reports' / 'technical_report.pdf'
arch = root / 'reports' / 'architecture.png'

# Use standard PDF fonts for predictable rendering.
navy = colors.HexColor('#102235')
teal = colors.HexColor('#159C8E')
muted = colors.HexColor('#536579')
light = colors.HexColor('#EAF1F5')
red = colors.HexColor('#B83D4A')
amber = colors.HexColor('#9A650B')

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='CoverTitle', parent=styles['Title'], fontName='Helvetica-Bold', fontSize=25, leading=30, textColor=navy, alignment=TA_LEFT, spaceAfter=10))
styles.add(ParagraphStyle(name='SubTitle', parent=styles['Normal'], fontName='Helvetica', fontSize=11, leading=16, textColor=muted, spaceAfter=8))
styles.add(ParagraphStyle(name='H1x', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=16, leading=20, textColor=navy, spaceBefore=5, spaceAfter=9))
styles.add(ParagraphStyle(name='H2x', parent=styles['Heading2'], fontName='Helvetica-Bold', fontSize=11.2, leading=14, textColor=teal, spaceBefore=7, spaceAfter=4))
styles.add(ParagraphStyle(name='Bodyx', parent=styles['BodyText'], fontName='Helvetica', fontSize=9.1, leading=13.2, textColor=colors.HexColor('#263746'), spaceAfter=6))
styles.add(ParagraphStyle(name='Smallx', parent=styles['BodyText'], fontName='Helvetica', fontSize=8.1, leading=11, textColor=muted, spaceAfter=4))
styles.add(ParagraphStyle(name='TableHeadx', parent=styles['BodyText'], fontName='Helvetica-Bold', fontSize=8.1, leading=10, textColor=colors.white))
styles.add(ParagraphStyle(name='TableCellx', parent=styles['BodyText'], fontName='Helvetica', fontSize=7.7, leading=10, textColor=colors.HexColor('#263746')))
styles.add(ParagraphStyle(name='Calloutx', parent=styles['BodyText'], fontName='Helvetica-Bold', fontSize=9.2, leading=13, textColor=navy, borderColor=teal, borderWidth=0.7, borderPadding=8, backColor=colors.HexColor('#F0F8F7'), spaceBefore=5, spaceAfter=8))
styles.add(ParagraphStyle(name='CodeX', parent=styles['Code'], fontName='Courier', fontSize=7.5, leading=10, backColor=light, borderPadding=6, spaceBefore=3, spaceAfter=6))

def P(text, style='Bodyx'):
    return Paragraph(text, styles[style])

def bullet(text):
    return Paragraph('&bull;&nbsp; ' + text, styles['Bodyx'])

def make_table(headers, rows, widths):
    data = [[P(h, 'TableHeadx') for h in headers]]
    for row in rows:
        data.append([P(str(cell), 'TableCellx') for cell in row])
    table = Table(data, colWidths=widths, repeatRows=1, hAlign='LEFT')
    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), navy),
        ('GRID', (0,0), (-1,-1), 0.35, colors.HexColor('#C9D4DC')),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F5F8FA')]),
    ]))
    return table

def footer(canvas, doc):
    canvas.saveState()
    w, h = A4
    canvas.setStrokeColor(colors.HexColor('#D6E0E6'))
    canvas.line(0.65*inch, 0.52*inch, w-0.65*inch, 0.52*inch)
    canvas.setFont('Helvetica', 7.5)
    canvas.setFillColor(muted)
    canvas.drawString(0.65*inch, 0.34*inch, 'FlytBase Agentic AI Engineer Assignment - Drone Security Analyst')
    canvas.drawRightString(w-0.65*inch, 0.34*inch, f'Page {doc.page}')
    canvas.restoreState()

story = []
# Cover and executive summary
story += [Spacer(1, 0.18*inch), P('DRONE SECURITY<br/>ANALYST AGENT', 'CoverTitle'),
          P('FlytBase Agentic AI Engineer - Assignment Prototype', 'SubTitle'),
          P('<b>Prepared by:</b> [Candidate name] &nbsp;&nbsp; <b>Report date:</b> [Submission date]<br/><b>Application URL:</b> [Add public deployed URL after deployment]', 'Smallx'),
          Spacer(1, 0.12*inch), P('1. Executive summary', 'H1x'),
          P('This prototype demonstrates a property-monitoring analyst that converts timestamped simulated drone observations into structured object events, cross-frame context, searchable frame records and security/safety alerts. It uses Python, Streamlit and SQLite. The assignment permits text descriptions to simulate video frames, so the prototype accepts descriptions such as "Blue Ford F150 truck entering the main gate" together with timestamped telemetry.', 'Bodyx'),
          P('Verified backend result: the bundled scenario indexes <b>18 frames</b>, creates <b>16 object-event records</b> and raises <b>4 alerts</b> (2 HIGH and 2 MEDIUM). The automated suite reports <b>12 tests passed</b>.', 'Calloutx'),
          P('<b>Scope note:</b> This is a simulation prototype. It does not ingest raw video pixels, connect to a physical drone or perform flight control. Object matching is heuristic and based only on supplied text attributes and timestamps.', 'Bodyx'),
          P('2. Feature specification', 'H1x'),
          P('<b>Value to a property owner.</b> A property owner or security operator needs a concise timeline of what was observed, the ability to search past observations, and timely notification when configured security or safety conditions occur. This prototype demonstrates those workflows from a repeatable simulated input stream.', 'Bodyx'),
          bullet('<b>Observation processing and context:</b> validate timestamped frame descriptions and telemetry, identify described objects/activities, and associate repeated observations across a session.'),
          bullet('<b>Security and safety response:</b> evaluate independent rules for loitering, restricted-area access, after-hours vehicle entry, low battery and excessive altitude; raise alerts with severity, evidence frame IDs and recommended next steps.'),
          bullet('<b>Queryable evidence:</b> store each frame, telemetry and extracted event in SQLite; support search by object type, text, location and timestamp.'),
          PageBreak()]

# Architecture page
story += [P('3. Architecture and data flow', 'H1x'),
          P('The pipeline is deliberately modular. The diagram below shows how the simulator, analyzer, context manager, rule engine, index and dashboard fit together.', 'Bodyx')]
img = Image(str(arch), width=5.0*inch*(730/975), height=5.0*inch)
story += [img, Spacer(1, 0.08*inch),
          P('<b>Module responsibilities:</b> `simulator.py` validates JSON frames and timestamps; `analyzer.py` extracts object/activity fields; `context_manager.py` tracks repeat observations; `alert_engine.py` evaluates policy; `database.py` stores the index; `query_engine.py` retrieves evidence; `app.py` presents the dashboard.', 'Smallx'),
          P('Storage model', 'H2x'),
          make_table(['Table', 'Stored fields'], [
              ('frames', 'Frame ID, timestamp, description, location, latitude, longitude, altitude, battery and source.'),
              ('events', 'Frame ID, timestamp, object type, attributes, activity, location, object key, occurrence count, first-seen, confidence and evidence.'),
              ('alerts', 'Alert key, timestamp, severity, alert type, title, description, evidence frame IDs, recommendation and status.'),
          ], [1.1*inch, 5.85*inch]),
          P('Indexes support frame timestamp/location, event object type/timestamp/object key/location, and alert timestamp/severity.', 'Smallx'),
          PageBreak()]

# assumptions and rules
story += [P('4. Scenario and assumptions', 'H1x'),
          P('The synthetic property scenario contains 18 timestamped frames over daytime and overnight monitoring. It includes a white sedan, repeated blue Ford F150 observations, routine pedestrian movement, a person in a restricted equipment yard, a person standing near the main gate over multiple observations, an after-hours delivery van and a low-battery telemetry reading.', 'Bodyx'),
          bullet('Descriptions are pre-generated labels for simulated frames, not model-generated captions from image pixels.'),
          bullet('Telemetry location identifies the area being monitored; coordinates are illustrative property coordinates.'),
          bullet('Timestamps include an explicit UTC offset (+05:30) and are processed as ISO-8601 values.'),
          bullet('Repeated vehicle identity is matched only from described attributes. Two real vehicles with identical descriptions could be merged incorrectly.'),
          bullet('Person continuity is approximated from same-location observations within a ten-minute gap. It is not a visual identity match.'),
          bullet('Loitering requires at least two standing observations at a configured gate location spanning three or more minutes.'),
          bullet('Alert thresholds and restricted zones are illustrative; a real site owner must approve its policies.'),
          P('5. Alert rules and recommendations', 'H1x'),
          make_table(['Alert', 'Trigger', 'Severity', 'Suggested response'], [
              ('Person loitering', 'At least two standing observations for one simulated track at a monitored gate, spanning 3+ minutes.', 'HIGH', 'Verify using an independent camera or guard patrol; preserve evidence.'),
              ('Person in restricted area', 'Person event located in a configured restricted-zone name.', 'HIGH', 'Verify access authorisation and ask an on-site guard to inspect.'),
              ('After-hours vehicle', 'Vehicle described entering between 22:00 and 06:00.', 'MEDIUM', 'Check visitor/delivery schedule; notify the on-duty guard if unapproved.'),
              ('Low drone battery', 'Telemetry battery below 20%.', 'MEDIUM', 'Notify the operator and follow the approved return-to-dock/battery-swap procedure.'),
              ('Altitude limit', 'Telemetry altitude above 120 metres.', 'HIGH', "Notify the operator and follow the site's approved altitude-correction procedure."),
          ], [1.25*inch, 2.15*inch, 0.65*inch, 2.9*inch]),
          P('A detection is not automatically an alert. For example, ordinary walking near the garden is logged but does not trigger a loitering alert.', 'Smallx'),
          PageBreak()]

# results and tests
story += [P('6. Prototype results', 'H1x'),
          P('The bundled sample scenario was processed through the Python backend pipeline. The resulting database summary is:', 'Bodyx'),
          make_table(['Metric', 'Result'], [('Frames indexed', '18'), ('Object-event records', '16'), ('Vehicle observations', '9'), ('Person observations', '7'), ('Alerts', '4'), ('High-priority alerts', '2'), ('Medium-priority alerts', '2')], [4.4*inch, 2.55*inch]),
          P('Selected output examples', 'H2x'),
          bullet('2026-12-01 12:00 +05:30 - Blue Ford F150 entering the main gate (F004).'),
          bullet('2026-12-01 16:00 +05:30 - Blue Ford F150 entering the main gate again (F007).'),
          bullet('2026-12-01 20:15 +05:30 - Person described inside the restricted equipment yard (F010); HIGH alert.'),
          bullet('2026-12-02 00:05 +05:30 - Same simulated person track standing near the main gate for four minutes across F012-F014; HIGH loitering alert.'),
          bullet('2026-12-02 01:10 +05:30 - Dark delivery van entering after hours (F016); MEDIUM alert.'),
          bullet('2026-12-02 06:30 +05:30 - Drone battery reported at 15% (F018); MEDIUM safety alert.'),
          P('7. Testing and verification', 'H1x'),
          P('Automated tests are in `tests/test_agent.py`. Run `python -m unittest discover -s tests -v`. <b>Verified result: 12 tests passed.</b>', 'Bodyx'),
          bullet('Blue Ford F150 extraction and entering activity; person extraction and standing activity.'),
          bullet('Empty-frame handling to prevent a false positive from "no person or vehicle visible".'),
          bullet('SQLite frame/event/alert persistence; telemetry storage; object and timestamp-range search; question retrieval.'),
          bullet('Midnight loitering, after-hours vehicle entry and low-battery alert generation.'),
          P('Python source and tests pass bytecode compilation. Install `requirements.txt` and launch Streamlit locally to complete the UI smoke test before recording and deployment.', 'Smallx'),
          PageBreak()]

# development, scale, limits
story += [P('8. AI-assisted development and engineering process', 'H1x'),
          P('An AI coding assistant was used to help decompose the assignment, draft module boundaries, propose the deterministic frame-description parser, generate initial alert-rule logic and propose test cases. The code was split into modules so ingestion, analysis, context, alert policy, persistence and presentation can be reviewed independently.', 'Bodyx'),
          P('Review checkpoints included validating the scenario schema, inspecting object/activity extraction, testing context association, verifying alert timestamps and evidence IDs, querying stored results, and running the automated test suite. An empty-frame false positive was found during review and corrected so an explicitly empty frame no longer creates person/vehicle events.', 'Bodyx'),
          P('The included `AI_AGENT_PROMPTS.md` contains starter prompts and review checkpoints. Before submission, update it with the actual coding-agent/IDE names and examples of changes personally reviewed or made. Do not claim to have used tools or performed steps you did not use.', 'Smallx'),
          P('9. Scalability and production considerations', 'H1x'),
          bullet('Use a stream ingestion service and message broker for buffering, back-pressure and replay.'),
          bullet('Replace text analysis with a video perception pipeline and multi-object tracker; tracker IDs would improve temporal association.'),
          bullet('Store original video/evidence clips in object storage and metadata in managed PostgreSQL; consider time-series extensions for telemetry.'),
          bullet('Use background workers, idempotent event IDs, retry/dead-letter handling, per-property alert policies, authentication, role-based access, audit logs and acknowledgement/escalation workflows.'),
          P('The design keeps perception, context, alert policy, storage and retrieval separate to limit coupling as input volume and deployment complexity increase.', 'Bodyx'),
          P('10. Limitations and next steps', 'H1x'),
          bullet('No raw video ingestion, pixel-level detection, physical drone connection or flight-control commands.'),
          bullet('No real visual tracker or verified object identity; matching is heuristic and based on simulated text attributes.'),
          bullet('Follow-up questions are retrieval-backed and deterministic, not a free-form LLM conversation.'),
          bullet('SQLite is local demonstration storage, not durable shared storage for a horizontally scaled system.'),
          P('Next: integrate a real video source, evaluate detector/tracker quality on representative footage, tune alert thresholds with a security operator, attach frame clips as evidence, and move event storage to a managed database with authentication and audit support.', 'Bodyx'),
          P('11. Submission links', 'H1x'),
          P('<b>Deployed application:</b> [Paste public Streamlit URL]<br/><b>Report:</b> [Paste shareable report URL]<br/><b>Walkthrough video:</b> [Paste 5-8 minute narrated video URL]', 'Calloutx')]

pdf = SimpleDocTemplate(str(out), pagesize=A4, rightMargin=0.65*inch, leftMargin=0.65*inch, topMargin=0.62*inch, bottomMargin=0.72*inch, title='Drone Security Analyst Agent - FlytBase Assignment Report', author='[Candidate name]')
pdf.build(story, onFirstPage=footer, onLaterPages=footer)
print(out)
