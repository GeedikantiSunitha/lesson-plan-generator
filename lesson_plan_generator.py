import fitz  # PyMuPDF
import pytesseract
from pdf2image import convert_from_path
import pandas as pd
import os
import re
from datetime import datetime, timedelta
import logging
from typing import List, Tuple, Dict, Optional
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LessonPlanGenerator:
    def __init__(self, poppler_path: str = None, tesseract_path: str = None):
        """
        Initialize the Lesson Plan Generator
        
        Args:
            poppler_path: Path to poppler binaries (for pdf2image)
            tesseract_path: Path to tesseract executable
        """
        self.poppler_path = poppler_path
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
        
        # Engineering branches and their common subjects
        self.engineering_branches = {
            'Computer Science': ['Programming', 'Data Structures', 'Algorithms', 'Database', 'Networks', 'Software Engineering'],
            'Mechanical': ['Thermodynamics', 'Mechanics', 'Manufacturing', 'Design', 'Materials', 'Fluid Mechanics'],
            'Electrical': ['Circuit Theory', 'Electronics', 'Power Systems', 'Control Systems', 'Electromagnetics', 'Digital Electronics'],
            'Civil': ['Structural Analysis', 'Concrete Technology', 'Surveying', 'Transportation', 'Hydraulics', 'Geotechnical'],
            'Electronics': ['Analog Electronics', 'Digital Electronics', 'Microprocessors', 'Communication', 'VLSI', 'Signal Processing'],
            'Chemical': ['Thermodynamics', 'Fluid Mechanics', 'Heat Transfer', 'Mass Transfer', 'Reaction Engineering', 'Process Control'],
            'Biotechnology': ['Biochemistry', 'Microbiology', 'Molecular Biology', 'Bioreactors', 'Downstream Processing', 'Bioinformatics'],
            'Aerospace': ['Aerodynamics', 'Flight Mechanics', 'Propulsion', 'Structures', 'Avionics', 'Space Technology']
        }
        
        # Common academic patterns
        self.unit_patterns = [
            r'(UNIT|Module|Chapter)\s*[-\s]*(\d+)[:\s]*(.+)',
            r'(Unit|Module|Chapter)\s*(\d+)[:\s]*(.+)',
            r'(\d+)\.\s*(UNIT|Module|Chapter)[:\s]*(.+)',
            r'(UNIT|Module|Chapter)\s*(\d+)[:\s]*(.+)',
        ]
        
        self.topic_patterns = [
            r'(\d+\.\d+)\s*(.+)',
            r'(\d+\))\s*(.+)',
            r'([a-z]\))\s*(.+)',
            r'•\s*(.+)',
            r'-\s*(.+)',
        ]

    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """
        Extract text from PDF using PyMuPDF first, fallback to OCR if needed
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Extracted text from the PDF
        """
        try:
            logger.info(f"Attempting to extract text from PDF: {pdf_path}")
            doc = fitz.open(pdf_path)
            text = ""
            
            for page_num, page in enumerate(doc):
                page_text = page.get_text()
                if page_text.strip():
                    text += f"\n--- Page {page_num + 1} ---\n{page_text}"
                else:
                    logger.warning(f"Page {page_num + 1} appears to be empty or image-based")
            
            doc.close()
            
            if text.strip():
                logger.info("Successfully extracted text using PyMuPDF")
                return text.strip()
            else:
                raise Exception("No text extracted from PDF")
                
        except Exception as e:
            logger.warning(f"PyMuPDF failed: {e}. Falling back to OCR...")
            return self._extract_text_using_ocr(pdf_path)

    def _extract_text_using_ocr(self, pdf_path: str) -> str:
        """
        Extract text from PDF using OCR (Tesseract)
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Extracted text from the PDF
        """
        try:
            if not self.poppler_path:
                logger.error("Poppler path not configured for OCR fallback")
                return ""
                
            images = convert_from_path(pdf_path, poppler_path=self.poppler_path)
            text = ""
            
            for i, image in enumerate(images):
                logger.info(f"Processing page {i+1} with OCR")
                page_text = pytesseract.image_to_string(image)
                text += f"\n--- Page {i+1} ---\n{page_text}"
            
            logger.info("Successfully extracted text using OCR")
            return text.strip()
            
        except Exception as e:
            logger.error(f"OCR extraction failed: {e}")
            return ""

    def parse_units_and_topics(self, text: str) -> List[Tuple[str, str]]:
        """
        Parse units and topics from extracted text - Improved version
        
        Args:
            text: Extracted text from PDF
            
        Returns:
            List of tuples containing (unit, topic)
        """
        units_topics = []
        lines = text.split('\n')
        
        logger.info(f"Parsing {len(lines)} lines of text")
        
        # Show first 30 lines for debugging
        for i in range(min(30, len(lines))):
            logger.info(f"Line {i + 1}: '{lines[i].strip()}'")
        
        current_unit = None
        current_topics = []
        
        # Only skip very specific non-course content
        strict_skip_keywords = [
            'reference book', 'text book', 'objectives:', 'outcomes:', 'course code:',
            'university', 'college', 'department', 'semester', 'year', 'b.tech',
            'total hours', 'lecture hours', 'tutorial hours', 'practical hours',
            'internal marks', 'external marks', 'total marks', 'credits',
            'prerequisites', 'co-requisites', 'course outcomes', 'program outcomes'
        ]
        
        for line_num, line in enumerate(lines):
            line = line.strip()
            if not line or line.startswith('---'):
                continue
            
            # Skip only very specific non-course content
            if any(keyword in line.lower() for keyword in strict_skip_keywords):
                logger.info(f"Skipping line {line_num + 1} (strict skip): '{line}'")
                continue
            
            # Check if this is a unit header (UNIT-I, UNIT-II, etc.)
            if re.match(r'^UNIT\s*[-]?[IVX]+', line, re.IGNORECASE):
                # Save previous unit and topics
                if current_unit and current_topics:
                    for topic in current_topics:
                        units_topics.append((current_unit, topic))
                
                # Start new unit
                current_unit = line
                current_topics = []
                logger.info(f"Found unit on line {line_num + 1}: '{line}'")
                continue
            
            # If we have a current unit, treat other lines as potential topics
            if current_unit and len(line) > 3:
                # Skip lines that are clearly not topics
                if any(skip in line.lower() for skip in ['page', 'chapter', 'table of contents', 'index']):
                    continue
                
                # Skip very short lines or lines that look like headers
                if len(line) < 5:
                    continue
                
                # Add as topic
                current_topics.append(line)
                logger.info(f"Added topic under {current_unit}: '{line}'")
        
        # Add remaining topics from last unit
        if current_unit and current_topics:
            for topic in current_topics:
                units_topics.append((current_unit, topic))
        
        logger.info(f"Total units/topics found: {len(units_topics)}")
        if units_topics:
            logger.info(f"Sample units: {[unit for unit, _ in units_topics[:3]]}")
            logger.info(f"Sample topics: {[topic for _, topic in units_topics[:3]]}")
        
        # If no units/topics found, try fallback parsing
        if not units_topics:
            logger.info("No units/topics found with standard patterns. Trying fallback parsing...")
            units_topics = self._fallback_parse_units_topics(text)
        
        # If still no units/topics found, try specialized parsing for exam syllabi
        if not units_topics:
            logger.info("No units/topics found with fallback parsing. Trying specialized exam syllabus parsing...")
            units_topics = self._parse_exam_syllabus(text)
        
        return units_topics

    def _fallback_parse_units_topics(self, text: str) -> List[Tuple[str, str]]:
        """
        Fallback parsing method for PDFs that don't follow standard patterns
        
        Args:
            text: Extracted text from PDF
            
        Returns:
            List of tuples containing (unit, topic)
        """
        units_topics = []
        lines = text.split('\n')
        
        # Remove empty lines and page markers
        lines = [line.strip() for line in lines if line.strip() and not line.strip().startswith('---')]
        
        if len(lines) < 5:
            logger.warning("Not enough content for fallback parsing")
            return units_topics
        
        # Skip content that's not course-related
        skip_keywords = [
            'reference book', 'text book', 'objectives', 'outcomes', 'course code',
            'university', 'college', 'department', 'semester', 'year', 'b.tech',
            'cse', 'ece', 'me', 'ce', 'ee', 'ai', 'ml', 'data science',
            'total hours', 'lecture hours', 'tutorial hours', 'practical hours',
            'internal marks', 'external marks', 'total marks', 'credits',
            'prerequisites', 'co-requisites', 'course outcomes', 'program outcomes'
        ]
        
        # Filter out non-course content
        filtered_lines = []
        for line in lines:
            # Skip lines that contain reference books, objectives, etc.
            # But allow actual unit headers (UNIT-I, UNIT-II, etc.)
            if any(keyword in line.lower() for keyword in skip_keywords) and not re.match(r'^UNIT\s*[-]?[IVX]+', line, re.IGNORECASE):
                continue
                
            # Skip lines that look like book references (contain authors, publishers)
            if re.search(r'[A-Z][a-z]+\s+[A-Z][a-z]+\.', line) or 'publisher' in line.lower() or 'edition' in line.lower():
                continue
                
            # Skip very short lines or common headers
            if len(line) < 3 or any(skip in line.lower() for skip in ['page', 'chapter', 'table of contents', 'index']):
                continue
                
            filtered_lines.append(line)
        
        logger.info(f"Filtered {len(lines)} lines down to {len(filtered_lines)} course-relevant lines")
        
        if len(filtered_lines) < 3:
            logger.warning("Not enough course content for fallback parsing")
            return units_topics
        
        # Try to identify sections by looking for lines that might be headers
        current_unit = None
        current_topics = []
        
        for i, line in enumerate(filtered_lines):
            # Check if this line looks like a unit header (longer, might have numbers)
            if (len(line) > 5 and 
                (re.match(r'^UNIT\s*[-]?[IVX]+', line, re.IGNORECASE) or  # UNIT-I, UNIT-II, etc.
                 re.search(r'\d', line) or 
                 any(word in line.lower() for word in ['unit', 'module', 'chapter', 'section', 'part']))):
                # Save previous unit and topics
                if current_unit and current_topics:
                    for topic in current_topics:
                        units_topics.append((current_unit, topic))
                
                current_unit = f"Unit {len(units_topics) // 5 + 1}: {line}"
                current_topics = []
                logger.info(f"Fallback unit found: '{current_unit}'")
                continue
            
            # If we have a current unit, treat other lines as topics
            if current_unit and len(line) > 5:
                # Skip lines that look like headers
                if not any(header in line.lower() for header in ['unit', 'module', 'chapter', 'section', 'part', 'page']):
                    current_topics.append(line)
                    logger.info(f"Fallback topic: '{line}'")
        
        # Add remaining topics from last unit
        if current_unit and current_topics:
            for topic in current_topics:
                units_topics.append((current_unit, topic))
        
        # If still no units found, create a generic structure from filtered content
        if not units_topics and filtered_lines:
            logger.info("Creating generic unit structure from filtered content")
            unit_size = max(1, len(filtered_lines) // 5)  # Split into ~5 units
            for i in range(0, len(filtered_lines), unit_size):
                unit_lines = filtered_lines[i:i + unit_size]
                if unit_lines:
                    unit_name = f"Unit {i // unit_size + 1}: {unit_lines[0][:50]}..."
                    for line in unit_lines:
                        if len(line) > 5:
                            units_topics.append((unit_name, line))
        
        logger.info(f"Fallback parsing found {len(units_topics)} units/topics")
        return units_topics

    def _parse_exam_syllabus(self, text: str) -> List[Tuple[str, str]]:
        """
        Specialized parser for exam syllabi (UGC NET, GATE, etc.)
        
        Args:
            text: Extracted text from PDF
            
        Returns:
            List of tuples containing (unit, topic)
        """
        units_topics = []
        lines = text.split('\n')
        
        # Remove empty lines and page markers
        lines = [line.strip() for line in lines if line.strip() and not line.strip().startswith('---')]
        
        # Skip content that's not syllabus-related
        skip_keywords = [
            'reference book', 'text book', 'course code', 'university', 'college', 
            'department', 'semester', 'year', 'b.tech', 'total hours', 'lecture hours', 
            'tutorial hours', 'practical hours', 'internal marks', 'external marks', 
            'total marks', 'credits', 'prerequisites', 'co-requisites', 'course outcomes', 
            'program outcomes', 'weightage', 'candidates', 'questions', 'marks', 'carrying',
            'graphical', 'pictorial', 'sighted', 'visually impaired', 'passage', 'equal number'
        ]
        
        # Filter out non-syllabus content
        filtered_lines = []
        for line in lines:
            # Skip lines that contain exam instructions, not syllabus content
            if any(keyword in line.lower() for keyword in skip_keywords):
                continue
                
            # Skip very short lines or common headers
            if len(line) < 3 or any(skip in line.lower() for skip in ['page', 'chapter', 'table of contents', 'index']):
                continue
                
            filtered_lines.append(line)
        
        logger.info(f"Exam syllabus parsing: filtered {len(lines)} lines down to {len(filtered_lines)} syllabus-relevant lines")
        
        if len(filtered_lines) < 3:
            logger.warning("Not enough syllabus content for exam parsing")
            return units_topics
        
        # Look for main syllabus sections
        current_unit = None
        current_topics = []
        
        for i, line in enumerate(filtered_lines):
            # Check if this line looks like a main syllabus section
            if (len(line) > 10 and 
                (re.search(r'\d+\.', line) or 
                 any(word in line.lower() for word in ['teaching', 'research', 'communication', 'mathematical', 'logical', 'data', 'people', 'development', 'environment', 'higher education', 'ict', 'information', 'technology']) and
                not any(word in line.lower() for word in ['objective', 'outcome', 'candidate', 'question', 'mark']))):
                
                # Save previous unit and topics
                if current_unit and current_topics:
                    for topic in current_topics:
                        units_topics.append((current_unit, topic))
                
                current_unit = f"Unit {len(units_topics) // 5 + 1}: {line}"
                current_topics = []
                logger.info(f"Exam syllabus unit found: '{current_unit}'")
                continue
            
            # If we have a current unit, treat other lines as topics
            if current_unit and len(line) > 5:
                # Skip lines that look like headers or instructions
                if not any(header in line.lower() for header in ['unit', 'module', 'chapter', 'section', 'part', 'page', 'objective', 'outcome', 'candidate', 'question', 'mark']):
                    current_topics.append(line)
                    logger.info(f"Exam syllabus topic: '{line}'")
        
        # Add remaining topics from last unit
        if current_unit and current_topics:
            for topic in current_topics:
                units_topics.append((current_unit, topic))
        
        # If still no units found, create a generic structure from filtered content
        if not units_topics and filtered_lines:
            logger.info("Creating generic unit structure from exam syllabus content")
            unit_size = max(1, len(filtered_lines) // 5)  # Split into ~5 units
            for i in range(0, len(filtered_lines), unit_size):
                unit_lines = filtered_lines[i:i + unit_size]
                if unit_lines:
                    unit_name = f"Unit {i // unit_size + 1}: {unit_lines[0][:50]}..."
                    for line in unit_lines:
                        if len(line) > 5:
                            units_topics.append((unit_name, line))
        
        logger.info(f"Exam syllabus parsing found {len(units_topics)} units/topics")
        return units_topics

    def generate_lesson_plan(self, units_topics: List[Tuple[str, str]], 
                           start_date_str: str = None,
                           topics_per_day: int = 2,
                           hours_per_topic: int = 1,
                           working_days_per_week: int = 5) -> pd.DataFrame:
        """
        Generate a structured lesson plan
        
        Args:
            units_topics: List of (unit, topic) tuples
            start_date_str: Start date in YYYY-MM-DD format
            topics_per_day: Number of topics to cover per day
            hours_per_topic: Hours allocated per topic
            working_days_per_week: Number of working days per week
            
        Returns:
            DataFrame containing the lesson plan
        """
        if not start_date_str:
            start_date_str = datetime.now().strftime("%Y-%m-%d")
        
        start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
        data = []
        
        current_date = start_date
        week = 1
        day_count = 0
        
        for i, (unit, topic) in enumerate(units_topics):
            # Calculate date
            if day_count >= working_days_per_week:
                week += 1
                day_count = 0
                # Skip to next week (assuming weekends)
                current_date += timedelta(days=2)
            
            # Format date
            formatted_date = current_date.strftime("%Y-%m-%d")
            day_name = current_date.strftime("%A")
            
            data.append({
                "S.No": len(data) + 1,
                "Week": week,
                "Day": day_name,
                "Date": formatted_date,
                "Unit": unit,
                "Topic": topic,
                "Hours": hours_per_topic,
                "Total Hours": hours_per_topic * topics_per_day
            })
            
            day_count += 1
            current_date += timedelta(days=1)
        
        return pd.DataFrame(data)

    def generate_lesson_plan_from_pdf(self, pdf_path: str, 
                                    output_excel: str = "lesson_plan_output.xlsx",
                                    start_date: str = None,
                                    topics_per_day: int = 2,
                                    hours_per_topic: int = 1) -> Dict:
        """
        Main function to generate lesson plan from PDF
        
        Args:
            pdf_path: Path to input PDF
            output_excel: Path for output Excel file
            start_date: Start date for the lesson plan
            topics_per_day: Number of topics per day
            hours_per_topic: Hours per topic
            
        Returns:
            Dictionary containing status and file path
        """
        try:
            logger.info(f"Starting lesson plan generation from: {pdf_path}")
            
            # Extract text from PDF
            text = self.extract_text_from_pdf(pdf_path)
            if not text:
                return {"success": False, "error": "Failed to extract text from PDF"}
            
            # Parse units and topics
            units_topics = self.parse_units_and_topics(text)
            if not units_topics:
                return {"success": False, "error": "No units/topics found in PDF"}
            
            logger.info(f"Found {len(units_topics)} topics across units")
            
            # Generate lesson plan
            df = self.generate_lesson_plan(
                units_topics, 
                start_date_str=start_date,
                topics_per_day=topics_per_day,
                hours_per_topic=hours_per_topic
            )
            
            # Save to Excel
            df.to_excel(output_excel, index=False, engine='openpyxl')
            
            # Generate summary
            summary = {
                "total_topics": int(len(units_topics)),
                "total_weeks": int(df['Week'].max()) if not df.empty else 0,
                "total_hours": int(df['Hours'].sum()) if not df.empty else 0,
                "units": list(set(df['Unit'].tolist())),
                "start_date": str(df['Date'].iloc[0]) if not df.empty else None,
                "end_date": str(df['Date'].iloc[-1]) if not df.empty else None
            }
            
            logger.info(f"Lesson plan generated successfully: {output_excel}")
            return {
                "success": True,
                "file_path": output_excel,
                "summary": summary,
                "data": df.to_dict('records')
            }
            
        except Exception as e:
            logger.error(f"Error generating lesson plan: {e}")
            return {"success": False, "error": str(e)}

    def create_sample_lesson_plan(self, branch: str = "Computer Science", 
                                start_date: str = None) -> pd.DataFrame:
        """
        Create a sample lesson plan for a specific engineering branch
        
        Args:
            branch: Engineering branch name
            start_date: Start date for the lesson plan
            
        Returns:
            DataFrame containing sample lesson plan
        """
        if branch not in self.engineering_branches:
            branch = "Computer Science"
        
        subjects = self.engineering_branches[branch]
        units_topics = []
        
        for i, subject in enumerate(subjects, 1):
            unit_name = f"UNIT {i}: {subject}"
            topics = [
                f"Introduction to {subject}",
                f"Fundamentals of {subject}",
                f"Advanced {subject} Concepts",
                f"{subject} Applications",
                f"Practical {subject} Implementation"
            ]
            
            for topic in topics:
                units_topics.append((unit_name, topic))
        
        return self.generate_lesson_plan(units_topics, start_date_str=start_date)

# Example usage and testing
if __name__ == "__main__":
    # Initialize generator
    generator = LessonPlanGenerator()
    
    # Example: Generate sample lesson plan
    sample_df = generator.create_sample_lesson_plan("Computer Science")
    sample_df.to_excel("sample_lesson_plan.xlsx", index=False)
    print("Sample lesson plan generated: sample_lesson_plan.xlsx")
    
    # Example: Process PDF (if available)
    # result = generator.generate_lesson_plan_from_pdf("path/to/your/syllabus.pdf")
    # if result["success"]:
    #     print(f"Lesson plan generated: {result['file_path']}")
    # else:
    #     print(f"Error: {result['error']}")
