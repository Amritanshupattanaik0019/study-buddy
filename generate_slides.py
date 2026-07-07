# /// script
# dependencies = [
#   "python-pptx",
# ]
# ///

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

def create_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    
    # Theme colors
    bg_color = RGBColor(10, 20, 45)       # Dark Navy
    text_white = RGBColor(255, 255, 255)  # White
    text_gray = RGBColor(180, 190, 210)   # Light Gray/Blue
    accent_green = RGBColor(100, 240, 150) # Neon Green
    accent_purple = RGBColor(200, 120, 255) # Neon Purple
    
    # Helper to style slide background
    def set_bg(slide):
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = bg_color
        
    # Helper to add standard slide title
    def add_title(slide, text):
        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.5), Inches(11.7), Inches(0.8))
        tf = title_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = text
        p.font.name = 'Arial'
        p.font.size = Pt(36)
        p.font.bold = True
        p.font.color.rgb = text_white
        return title_box
        
    # Slide 1: Title Slide (Blank Layout)
    slide_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(slide_layout)
    set_bg(slide)
    
    # Title & Subtitle in single text frame
    title_box = slide.shapes.add_textbox(Inches(1.0), Inches(2.0), Inches(11.333), Inches(4.5))
    tf = title_box.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = "STUDYBUDDY"
    p.font.name = 'Arial'
    p.font.size = Pt(64)
    p.font.bold = True
    p.font.color.rgb = text_white
    p.alignment = PP_ALIGN.LEFT
    
    p2 = tf.add_paragraph()
    p2.text = "Automated | Secure | Intelligent Academic Concierge"
    p2.font.name = 'Arial'
    p2.font.size = Pt(24)
    p2.font.color.rgb = accent_green
    p2.alignment = PP_ALIGN.LEFT
    p2.space_before = Pt(10)
    
    p3 = tf.add_paragraph()
    p3.text = "\nIntensive Vibe Coding Capstone Project"
    p3.font.name = 'Arial'
    p3.font.size = Pt(16)
    p3.font.color.rgb = text_gray
    p3.alignment = PP_ALIGN.LEFT
    p3.space_before = Pt(20)
    
    p4 = tf.add_paragraph()
    p4.text = "Presented by Amritanshupattanaik0019"
    p4.font.name = 'Arial'
    p4.font.size = Pt(16)
    p4.font.bold = True
    p4.font.color.rgb = accent_purple
    p4.space_before = Pt(10)
    
    # Slide 2: Problem Statement
    slide = prs.slides.add_slide(slide_layout)
    set_bg(slide)
    add_title(slide, "The Problem")
    
    content_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.7), Inches(5.0))
    tf = content_box.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = "Academic Overhead & Cognitive Overload"
    p.font.name = 'Arial'
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = accent_purple
    
    points = [
        "Traditional study planning is manual, static, and tedious to maintain.",
        "Typical LLM assistants lack access to actual student profiles and academic databases, preventing personalization.",
        "Privacy vulnerabilities often leak sensitive student data (names, emails, phones) to public API logs."
    ]
    for pt in points:
        p_item = tf.add_paragraph()
        p_item.text = "• " + pt
        p_item.font.name = 'Arial'
        p_item.font.size = Pt(20)
        p_item.font.color.rgb = text_white
        p_item.space_before = Pt(14)
        
    # Slide 3: Solution Architecture
    slide = prs.slides.add_slide(slide_layout)
    set_bg(slide)
    add_title(slide, "Solution Architecture")
    
    content_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.7), Inches(5.0))
    tf = content_box.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = "Multi-Agent Graph Orchestration (ADK 2.0)"
    p.font.name = 'Arial'
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = accent_green
    
    arch_points = [
        "Security Checkpoint: Sanitizes inputs and guards boundaries before reaching LLMs.",
        "Study Orchestrator: Receives safe inputs and coordinates specialist sub-agents.",
        "Specialist sub-agents: schedule_planner (timetables) and quiz_wizard (quizzes/flashcards).",
        "MCP Server: Exposes local tool integrations for student profiles and resources.",
        "Human-in-the-Loop: Pauses execution to allow user-customization before finalizing."
    ]
    for pt in arch_points:
        p_item = tf.add_paragraph()
        p_item.text = "• " + pt
        p_item.font.name = 'Arial'
        p_item.font.size = Pt(18)
        p_item.font.color.rgb = text_white
        p_item.space_before = Pt(12)

    # Slide 4: Key Features (Security & MCP)
    slide = prs.slides.add_slide(slide_layout)
    set_bg(slide)
    add_title(slide, "Key Features: Safety & MCP Integration")
    
    content_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.7), Inches(5.0))
    tf = content_box.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = "Security Checkpoint Controls"
    p.font.name = 'Arial'
    p.font.size = Pt(22)
    p.font.bold = True
    p.font.color.rgb = accent_purple
    
    sec_points = [
        "PII Redaction: Automatically scrubs emails and phone numbers.",
        "Prompt Injection: Keyword filtering blocks adversarial prompts (jailbreaks).",
        "Domain Enforcement: Blocks harmful and non-academic query attempts.",
        "Structured Audit Logging: Outputs JSON records with severity levels (INFO, WARNING, CRITICAL)."
    ]
    for pt in sec_points:
        p_item = tf.add_paragraph()
        p_item.text = "  - " + pt
        p_item.font.name = 'Arial'
        p_item.font.size = Pt(18)
        p_item.font.color.rgb = text_white
        p_item.space_before = Pt(6)
        
    p_mcp = tf.add_paragraph()
    p_mcp.text = "\nMCP Server Tools"
    p_mcp.font.name = 'Arial'
    p_mcp.font.size = Pt(22)
    p_mcp.font.bold = True
    p_mcp.font.color.rgb = accent_green
    p_mcp.space_before = Pt(10)
    
    mcp_points = [
        "get_student_profile: Returns major and active courses.",
        "search_study_resources: Resolves online educational references.",
        "calculate_gpa: Helper utility computing GPA weights."
    ]
    for pt in mcp_points:
        p_item = tf.add_paragraph()
        p_item.text = "  - " + pt
        p_item.font.name = 'Arial'
        p_item.font.size = Pt(18)
        p_item.font.color.rgb = text_white
        p_item.space_before = Pt(6)
        
    # Slide 5: Value & Impact
    slide = prs.slides.add_slide(slide_layout)
    set_bg(slide)
    add_title(slide, "Value & Impact")
    
    content_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.7), Inches(5.0))
    tf = content_box.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = "Empowering Students and Safeguarding Privacy"
    p.font.name = 'Arial'
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = accent_green
    
    impact_points = [
        "Eliminates Manual Configuration: Automatically aligns schedules with student syllabi.",
        "Zero-Trust Data Protection: Keeps student data scrubbed and secure from API log leakage.",
        "Interactive Reinforcement: Pairs schedules with generated study flashcards and quizzes.",
        "Standardized and Extensible: Easily integrates with external APIs and calendars."
    ]
    for pt in impact_points:
        p_item = tf.add_paragraph()
        p_item.text = "• " + pt
        p_item.font.name = 'Arial'
        p_item.font.size = Pt(20)
        p_item.font.color.rgb = text_white
        p_item.space_before = Pt(14)
        
    prs.save("StudyBuddy_Presentation.pptx")
    print("Presentation saved successfully as StudyBuddy_Presentation.pptx")

if __name__ == "__main__":
    create_presentation()
