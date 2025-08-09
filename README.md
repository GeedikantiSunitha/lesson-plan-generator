# Engineering Lesson Plan Generator

A comprehensive web application for generating structured lesson plans from PDF syllabi for all engineering branches. This tool automatically extracts units and topics from PDF documents and creates detailed lesson plans with proper scheduling.

## 🚀 Features

- **PDF Text Extraction**: Advanced PDF processing with OCR fallback for image-based PDFs
- **Multi-Branch Support**: Pre-configured templates for all major engineering branches
- **Smart Parsing**: Intelligent unit and topic extraction from various PDF formats
- **Flexible Scheduling**: Customizable topics per day and hours per topic
- **Modern Web Interface**: Beautiful, responsive UI with drag-and-drop file upload
- **Excel Export**: Generate downloadable Excel files with detailed lesson plans
- **Sample Generation**: Quick sample lesson plans for all engineering branches

## 🏗️ Supported Engineering Branches

- **Computer Science**: Programming, Data Structures, Algorithms, Database, Networks, Software Engineering
- **Mechanical**: Thermodynamics, Mechanics, Manufacturing, Design, Materials, Fluid Mechanics
- **Electrical**: Circuit Theory, Electronics, Power Systems, Control Systems, Electromagnetics, Digital Electronics
- **Civil**: Structural Analysis, Concrete Technology, Surveying, Transportation, Hydraulics, Geotechnical
- **Electronics**: Analog Electronics, Digital Electronics, Microprocessors, Communication, VLSI, Signal Processing
- **Chemical**: Thermodynamics, Fluid Mechanics, Heat Transfer, Mass Transfer, Reaction Engineering, Process Control
- **Biotechnology**: Biochemistry, Microbiology, Molecular Biology, Bioreactors, Downstream Processing, Bioinformatics
- **Aerospace**: Aerodynamics, Flight Mechanics, Propulsion, Structures, Avionics, Space Technology

## 📋 Requirements

### System Requirements
- Python 3.8 or higher
- Windows 10/11 (for OCR functionality)
- 4GB RAM minimum
- 500MB free disk space

### External Dependencies (Optional for OCR)
- **Tesseract OCR**: For processing image-based PDFs
- **Poppler**: For PDF to image conversion

## 🛠️ Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd lesson-plan-generator
```

### 2. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 3. Install External Dependencies (Optional)

#### For Windows:
1. **Tesseract OCR**:
   - Download from: https://github.com/UB-Mannheim/tesseract/wiki
   - Install to: `C:\Program Files\Tesseract-OCR\`
   - Add to PATH: `C:\Program Files\Tesseract-OCR\`

2. **Poppler**:
   - Download from: https://github.com/oschwartz10612/poppler-windows/releases
   - Extract to: `C:\poppler\`
   - Add to PATH: `C:\poppler\bin\`

#### For Linux:
```bash
# Ubuntu/Debian
sudo apt-get install tesseract-ocr poppler-utils

# CentOS/RHEL
sudo yum install tesseract poppler-utils
```

#### For macOS:
```bash
# Using Homebrew
brew install tesseract poppler
```

### 4. Configure Paths (Optional)
If you installed external dependencies in custom locations, update the paths in `lesson_plan_generator.py`:

```python
generator = LessonPlanGenerator(
    poppler_path=r"C:\path\to\poppler\bin",
    tesseract_path=r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)
```

## 🚀 Quick Start

### Method 1: Web Interface (Recommended)
```bash
python app.py
```
Then open your browser and navigate to: `http://localhost:5000`

### Method 2: Command Line
```python
from lesson_plan_generator import LessonPlanGenerator

# Initialize generator
generator = LessonPlanGenerator()

# Generate lesson plan from PDF
result = generator.generate_lesson_plan_from_pdf(
    pdf_path="path/to/your/syllabus.pdf",
    output_excel="lesson_plan.xlsx",
    start_date="2025-01-15",
    topics_per_day=2,
    hours_per_topic=1
)

if result['success']:
    print(f"Lesson plan generated: {result['file_path']}")
else:
    print(f"Error: {result['error']}")
```

### Method 3: Generate Sample Lesson Plan
```python
# Generate sample for Computer Science
df = generator.create_sample_lesson_plan("Computer Science")
df.to_excel("sample_lesson_plan.xlsx", index=False)
```

## 📖 Usage Guide

### Web Interface Usage

1. **Upload PDF**: Drag and drop or click to upload your syllabus PDF
2. **Configure Settings**:
   - Select engineering branch
   - Set start date
   - Choose topics per day (default: 2)
   - Set hours per topic (default: 1)
3. **Generate**: Click "Generate Lesson Plan" button
4. **Download**: Download the generated Excel file

### PDF Format Requirements

For best results, ensure your PDF contains:
- Clear unit headings (e.g., "UNIT 1:", "Module 1:", "Chapter 1:")
- Numbered topics (e.g., "1.1 Introduction", "1.2 Fundamentals")
- Structured content with proper formatting

### Output Format

The generated Excel file contains:
- **S.No**: Sequential numbering
- **Week**: Week number
- **Day**: Day of the week
- **Date**: Scheduled date
- **Unit**: Unit name from PDF
- **Topic**: Topic name from PDF
- **Hours**: Hours allocated per topic
- **Total Hours**: Total hours for the day

## 🔧 Configuration

### Customizing Engineering Branches
Edit the `engineering_branches` dictionary in `lesson_plan_generator.py`:

```python
self.engineering_branches = {
    'Your Branch': ['Subject 1', 'Subject 2', 'Subject 3'],
    # Add more branches as needed
}
```

### Adjusting Parsing Patterns
Modify the regex patterns in `lesson_plan_generator.py`:

```python
self.unit_patterns = [
    r'(UNIT|Module|Chapter)\s*[-\s]*(\d+)[:\s]*(.+)',
    # Add more patterns as needed
]

self.topic_patterns = [
    r'(\d+\.\d+)\s*(.+)',
    # Add more patterns as needed
]
```

## 🐛 Troubleshooting

### Common Issues

1. **PDF Text Extraction Fails**:
   - Ensure PDF is not password-protected
   - Try OCR fallback by installing Tesseract
   - Check PDF format and quality

2. **No Units/Topics Found**:
   - Verify PDF contains structured content
   - Check unit and topic formatting
   - Try sample generation first

3. **OCR Not Working**:
   - Verify Tesseract installation
   - Check PATH environment variable
   - Install language packs if needed

4. **Web Interface Not Loading**:
   - Check if port 5000 is available
   - Verify all dependencies are installed
   - Check firewall settings

### Debug Mode
Enable debug logging by modifying the logging level in `lesson_plan_generator.py`:

```python
logging.basicConfig(level=logging.DEBUG)
```

## 📁 Project Structure

```
lesson-plan-generator/
├── app.py                      # Flask web application
├── lesson_plan_generator.py    # Core lesson plan generator
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── templates/
│   └── index.html             # Web interface template
├── uploads/                   # Uploaded PDF files
├── outputs/                   # Generated lesson plans
└── sample_lesson_plan.xlsx    # Sample output
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue on GitHub
- Check the troubleshooting section
- Review the documentation

## 🔄 Updates

### Version 1.0.0
- Initial release
- PDF text extraction with OCR fallback
- Web interface with drag-and-drop upload
- Support for 8 engineering branches
- Excel export functionality
- Sample lesson plan generation

## 🙏 Acknowledgments

- PyMuPDF for PDF processing
- Tesseract for OCR capabilities
- Flask for web framework
- Bootstrap for UI components
- Font Awesome for icons
