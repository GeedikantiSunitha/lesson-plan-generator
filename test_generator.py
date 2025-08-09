#!/usr/bin/env python3
"""
Test script for Engineering Lesson Plan Generator
Demonstrates the functionality with sample data
"""

import os
import sys
from datetime import datetime
from lesson_plan_generator import LessonPlanGenerator

def test_basic_functionality():
    """Test basic lesson plan generation"""
    print("🧪 Testing Basic Functionality")
    print("-" * 40)
    
    # Initialize generator
    generator = LessonPlanGenerator()
    
    # Test sample generation for different branches
    branches = ["Computer Science", "Mechanical", "Electrical", "Civil"]
    
    for branch in branches:
        print(f"\n📚 Testing {branch} branch...")
        try:
            df = generator.create_sample_lesson_plan(branch)
            print(f"✅ Generated {len(df)} topics for {branch}")
            print(f"   Total weeks: {df['Week'].max()}")
            print(f"   Total hours: {df['Hours'].sum()}")
            
            # Save sample file
            filename = f"sample_{branch.lower().replace(' ', '_')}.xlsx"
            df.to_excel(filename, index=False)
            print(f"   Saved to: {filename}")
            
        except Exception as e:
            print(f"❌ Error generating {branch}: {e}")

def test_custom_lesson_plan():
    """Test custom lesson plan generation"""
    print("\n\n🧪 Testing Custom Lesson Plan Generation")
    print("-" * 40)
    
    generator = LessonPlanGenerator()
    
    # Create custom units and topics
    custom_units_topics = [
        ("UNIT 1: Introduction to Engineering", "1.1 What is Engineering?"),
        ("UNIT 1: Introduction to Engineering", "1.2 Engineering Disciplines"),
        ("UNIT 1: Introduction to Engineering", "1.3 Problem Solving Methods"),
        ("UNIT 2: Mathematics for Engineers", "2.1 Calculus Fundamentals"),
        ("UNIT 2: Mathematics for Engineers", "2.2 Linear Algebra"),
        ("UNIT 2: Mathematics for Engineers", "2.3 Differential Equations"),
        ("UNIT 3: Physics and Mechanics", "3.1 Classical Mechanics"),
        ("UNIT 3: Physics and Mechanics", "3.2 Thermodynamics"),
        ("UNIT 3: Physics and Mechanics", "3.3 Electromagnetism"),
        ("UNIT 4: Materials Science", "4.1 Material Properties"),
        ("UNIT 4: Materials Science", "4.2 Material Selection"),
        ("UNIT 4: Materials Science", "4.3 Manufacturing Processes"),
    ]
    
    print("📝 Generating custom lesson plan...")
    
    # Generate lesson plan with custom parameters
    df = generator.generate_lesson_plan(
        units_topics=custom_units_topics,
        start_date_str="2025-01-15",
        topics_per_day=2,
        hours_per_topic=1.5,
        working_days_per_week=5
    )
    
    print(f"✅ Generated custom lesson plan with {len(df)} topics")
    print(f"   Total weeks: {df['Week'].max()}")
    print(f"   Total hours: {df['Hours'].sum()}")
    print(f"   Start date: {df['Date'].iloc[0]}")
    print(f"   End date: {df['Date'].iloc[-1]}")
    
    # Save custom lesson plan
    df.to_excel("custom_lesson_plan.xlsx", index=False)
    print("   Saved to: custom_lesson_plan.xlsx")
    
    # Display first few rows
    print("\n📋 Sample of generated lesson plan:")
    print(df.head(10).to_string(index=False))

def test_pdf_parsing():
    """Test PDF text parsing functionality"""
    print("\n\n🧪 Testing PDF Text Parsing")
    print("-" * 40)
    
    generator = LessonPlanGenerator()
    
    # Create sample PDF text (simulating extracted text)
    sample_pdf_text = """
    UNIT 1: Introduction to Programming
    1.1 What is Programming?
    1.2 Programming Languages
    1.3 Algorithm Design
    
    UNIT 2: Data Structures
    2.1 Arrays and Lists
    2.2 Stacks and Queues
    2.3 Trees and Graphs
    
    UNIT 3: Object-Oriented Programming
    3.1 Classes and Objects
    3.2 Inheritance and Polymorphism
    3.3 Design Patterns
    """
    
    print("📄 Parsing sample PDF text...")
    
    # Parse units and topics
    units_topics = generator.parse_units_and_topics(sample_pdf_text)
    
    print(f"✅ Parsed {len(units_topics)} topics from sample text")
    
    # Display parsed results
    print("\n📋 Parsed Units and Topics:")
    for i, (unit, topic) in enumerate(units_topics, 1):
        print(f"   {i}. {unit}")
        print(f"      Topic: {topic}")
    
    # Generate lesson plan from parsed data
    df = generator.generate_lesson_plan(units_topics, start_date_str="2025-02-01")
    df.to_excel("parsed_lesson_plan.xlsx", index=False)
    print(f"\n✅ Generated lesson plan from parsed text: parsed_lesson_plan.xlsx")

def test_engineering_branches():
    """Test all engineering branches"""
    print("\n\n🧪 Testing All Engineering Branches")
    print("-" * 40)
    
    generator = LessonPlanGenerator()
    
    print("🏗️ Available Engineering Branches:")
    for i, branch in enumerate(generator.engineering_branches.keys(), 1):
        subjects = generator.engineering_branches[branch]
        print(f"   {i}. {branch}")
        print(f"      Subjects: {', '.join(subjects[:3])}{'...' if len(subjects) > 3 else ''}")
    
    print(f"\n📊 Total branches supported: {len(generator.engineering_branches)}")

def test_error_handling():
    """Test error handling scenarios"""
    print("\n\n🧪 Testing Error Handling")
    print("-" * 40)
    
    generator = LessonPlanGenerator()
    
    # Test with empty text
    print("📝 Testing empty text parsing...")
    empty_result = generator.parse_units_and_topics("")
    print(f"   Empty text result: {len(empty_result)} topics")
    
    # Test with invalid date
    print("📅 Testing invalid date handling...")
    try:
        df = generator.generate_lesson_plan([("UNIT 1", "Topic 1")], start_date_str="invalid-date")
        print("   Invalid date handled gracefully")
    except Exception as e:
        print(f"   Date error: {e}")
    
    # Test with no units/topics
    print("📋 Testing no units/topics scenario...")
    try:
        df = generator.generate_lesson_plan([])
        print(f"   Empty units result: {len(df)} rows")
    except Exception as e:
        print(f"   Empty units error: {e}")

def main():
    """Main test function"""
    print("=" * 60)
    print("🧪 Engineering Lesson Plan Generator - Test Suite")
    print("=" * 60)
    
    try:
        # Run all tests
        test_basic_functionality()
        test_custom_lesson_plan()
        test_pdf_parsing()
        test_engineering_branches()
        test_error_handling()
        
        print("\n\n🎉 All tests completed successfully!")
        print("\n📁 Generated files:")
        for filename in os.listdir('.'):
            if filename.endswith('.xlsx') and filename.startswith(('sample_', 'custom_', 'parsed_')):
                print(f"   - {filename}")
        
        print("\n🚀 To start the web application:")
        print("   python app.py")
        
    except Exception as e:
        print(f"\n❌ Test suite failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
