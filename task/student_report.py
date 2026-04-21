# Student Performance Analysis System (Enhanced Interactive GUI)
# Python 3.14 Compatible
# Install:
# py -m pip install customtkinter pandas numpy matplotlib openpyxl reportlab pillow seaborn

import customtkinter as ctk
from tkinter import messagebox, filedialog
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from PIL import Image, ImageTk
import seaborn as sns
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, PageBreak, KeepTogether
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter, A4
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment, numbers
from openpyxl.utils import get_column_letter
from datetime import datetime
from io import BytesIO
import os

# -----------------------------------
# APP SETTINGS
# -----------------------------------
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# -----------------------------------
# DATA STORAGE
# -----------------------------------
students = []
current_df = None

# -----------------------------------
# UTILITY FUNCTIONS
# -----------------------------------

def clear_fields():
    name_entry.delete(0, "end")
    maths_cie_entry.delete(0, "end")
    maths_see_entry.delete(0, "end")
    science_cie_entry.delete(0, "end")
    science_see_entry.delete(0, "end")
    english_cie_entry.delete(0, "end")
    english_see_entry.delete(0, "end")


def add_student():
    try:
        name = name_entry.get().strip()
        
        # Get all input values (CIE and SEE 0-100)
        maths_cie_str = maths_cie_entry.get().strip()
        maths_see_str = maths_see_entry.get().strip()
        science_cie_str = science_cie_entry.get().strip()
        science_see_str = science_see_entry.get().strip()
        english_cie_str = english_cie_entry.get().strip()
        english_see_str = english_see_entry.get().strip()

        if not name:
            messagebox.showerror("Error", "Name cannot be empty")
            return

        if not all([maths_cie_str, maths_see_str, science_cie_str, 
                   science_see_str, english_cie_str, english_see_str]):
            messagebox.showerror("Error", "All marks fields are required")
            return

        # Convert to float
        maths_cie = float(maths_cie_str)
        maths_see = float(maths_see_str)
        science_cie = float(science_cie_str)
        science_see = float(science_see_str)
        english_cie = float(english_cie_str)
        english_see = float(english_see_str)

        # Validate each component is 0-100
        cie_marks = [maths_cie, science_cie, english_cie]
        see_marks = [maths_see, science_see, english_see]
        
        for mark in cie_marks + see_marks:
            if mark < 0 or mark > 100:
                messagebox.showerror("Error", "CIE and SEE marks must be between 0-100")
                return

        # Convert to 50-50 scale (normalize and convert)
        # CIE (0-100) → (0-50): multiply by 0.5
        # SEE (0-100) → (0-50): multiply by 0.5
        # Final = CIE_converted + SEE_converted (total 0-100)
        
        maths_cie_50 = maths_cie * 0.5
        maths_see_50 = maths_see * 0.5
        maths_final = maths_cie_50 + maths_see_50
        
        science_cie_50 = science_cie * 0.5
        science_see_50 = science_see * 0.5
        science_final = science_cie_50 + science_see_50
        
        english_cie_50 = english_cie * 0.5
        english_see_50 = english_see * 0.5
        english_final = english_cie_50 + english_see_50

        if any(s['name'] == name for s in students):
            messagebox.showerror("Error", "Student already exists")
            return

        # Store with both CIE/SEE (original) and final marks
        students.append({
            'name': name,
            'maths_cie': maths_cie,
            'maths_see': maths_see,
            'maths_cie_50': maths_cie_50,
            'maths_see_50': maths_see_50,
            'maths_final': maths_final,
            'science_cie': science_cie,
            'science_see': science_see,
            'science_cie_50': science_cie_50,
            'science_see_50': science_see_50,
            'science_final': science_final,
            'english_cie': english_cie,
            'english_see': english_see,
            'english_cie_50': english_cie_50,
            'english_see_50': english_see_50,
            'english_final': english_final
        })

        avg = (maths_final + science_final + english_final) / 3
        textbox.insert("end", f"✓ {name} added successfully! (Final Avg: {avg:.2f}/100)\n")
        clear_fields()
        update_student_count()

    except ValueError:
        messagebox.showerror("Error", "Marks must be numeric values")
    except Exception as e:
        messagebox.showerror("Error", f"Unexpected error: {str(e)}")


def create_dataframe():
    """Create dataframe from student data with final marks calculation"""
    if not students:
        return None
    
    data = []
    for student in students:
        data.append({
            'Name': student['name'],
            'Maths_CIE': student['maths_cie'],
            'Maths_SEE': student['maths_see'],
            'Maths_Final': student['maths_final'],
            'Science_CIE': student['science_cie'],
            'Science_SEE': student['science_see'],
            'Science_Final': student['science_final'],
            'English_CIE': student['english_cie'],
            'English_SEE': student['english_see'],
            'English_Final': student['english_final'],
        })
    
    df = pd.DataFrame(data)
    
    # Calculate totals and averages based on final marks (out of 300)
    df["Total"] = df[["Maths_Final", "Science_Final", "English_Final"]].sum(axis=1)
    df["Average"] = np.round(df["Total"] / 3, 2)

    def grade(avg):
        if avg >= 90:
            return "A+"
        elif avg >= 80:
            return "A"
        elif avg >= 70:
            return "B"
        elif avg >= 60:
            return "C"
        else:
            return "Fail"

    df["Grade"] = df["Average"].apply(grade)
    df["Rank"] = df["Total"].rank(ascending=False, method="dense").astype(int)

    return df


def get_statistics(df):
    """Calculate comprehensive statistics"""
    stats = {
        'total_students': len(df),
        'avg_maths': df['Maths_Final'].mean(),
        'avg_science': df['Science_Final'].mean(),
        'avg_english': df['English_Final'].mean(),
        'class_average': df['Average'].mean(),
        'highest': df['Average'].max(),
        'lowest': df['Average'].min(),
        'passed': len(df[df['Grade'] != 'Fail']),
        'failed': len(df[df['Grade'] == 'Fail'])
    }
    return stats


def update_student_count():
    """Update the student count display"""
    count_label.configure(text=f"Total Students: {len(students)}")


def show_report():
    if len(students) == 0:
        messagebox.showerror("Error", "No Data Available")
        return

    global current_df
    current_df = create_dataframe()
    stats = get_statistics(current_df)

    textbox.delete("1.0", "end")
    
    # Display header
    textbox.insert("end", "="*120 + "\n")
    textbox.insert("end", "STUDENT PERFORMANCE REPORT (CIE: 0-100 + SEE: 0-100 → FINAL: 0-100)\n")
    textbox.insert("end", f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    textbox.insert("end", "="*120 + "\n\n")
    
    # Display statistics
    textbox.insert("end", "CLASS STATISTICS:\n")
    textbox.insert("end", f"  Total Students: {stats['total_students']}\n")
    textbox.insert("end", f"  Passed: {stats['passed']} | Failed: {stats['failed']}\n")
    textbox.insert("end", f"  Class Average (Final): {stats['class_average']:.2f}/100\n")
    textbox.insert("end", f"  Highest Score: {stats['highest']:.2f}/100\n")
    textbox.insert("end", f"  Lowest Score: {stats['lowest']:.2f}/100\n")
    textbox.insert("end", f"  Average - Maths: {stats['avg_maths']:.2f}, Science: {stats['avg_science']:.2f}, English: {stats['avg_english']:.2f}\n\n")
    
    # Display detailed table with CIE/SEE breakdown
    textbox.insert("end", "DETAILED REPORT (CIE + SEE = FINAL):\n")
    textbox.insert("end", "-"*120 + "\n")
    
    # Create detailed report with CIE/SEE conversion
    for idx, student in enumerate(students, 1):
        name = student['name']
        m_cie = student['maths_cie']
        m_see = student['maths_see']
        m_final = student['maths_final']
        s_cie = student['science_cie']
        s_see = student['science_see']
        s_final = student['science_final']
        e_cie = student['english_cie']
        e_see = student['english_see']
        e_final = student['english_final']
        total = m_final + s_final + e_final
        avg = total / 3
        
        grade_val = "A+" if avg >= 90 else "A" if avg >= 80 else "B" if avg >= 70 else "C" if avg >= 60 else "Fail"
        rank = current_df[current_df['Name'] == name]['Rank'].values[0]
        
        textbox.insert("end", f"\n{idx}. {name:20} | Rank: {rank}\n")
        textbox.insert("end", f"   Maths:   CIE:{m_cie:5.1f}/100 + SEE:{m_see:5.1f}/100 → Final: {m_final:5.1f}/100\n")
        textbox.insert("end", f"   Science: CIE:{s_cie:5.1f}/100 + SEE:{s_see:5.1f}/100 → Final: {s_final:5.1f}/100\n")
        textbox.insert("end", f"   English: CIE:{e_cie:5.1f}/100 + SEE:{e_see:5.1f}/100 → Final: {e_final:5.1f}/100\n")
        textbox.insert("end", f"   Total: {total:.1f}/300 | Average: {avg:.2f}/100 | Grade: {grade_val}\n")
    
    textbox.insert("end", "\n" + "-"*120 + "\n")


def save_excel():
    if len(students) == 0:
        messagebox.showerror("Error", "No Data Available")
        return

    df = create_dataframe()
    filename = f"Student_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Student Report"
    
    # Title
    ws['A1'] = "STUDENT PERFORMANCE REPORT (CIE + SEE = FINAL MARKS)"
    ws['A1'].font = Font(size=14, bold=True, color="FFFFFF")
    ws['A1'].fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    ws.merge_cells('A1:S1')
    ws['A1'].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 25
    
    # Date
    ws['A2'] = f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    ws['A2'].font = Font(italic=True, size=10)
    ws.merge_cells('A2:S2')
    ws.row_dimensions[2].height = 15
    
    # Detailed student data with CIE/SEE
    data_row = 4
    ws[f'A{data_row}'] = "DETAILED STUDENT PERFORMANCE"
    ws[f'A{data_row}'].font = Font(bold=True, size=12, color="FFFFFF")
    ws[f'A{data_row}'].fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    ws.merge_cells(f'A{data_row}:S{data_row}')
    
    # Headers
    header_row = data_row + 1
    headers = ['Name', 'Maths_CIE', 'Maths_SEE', 'Maths_Final', 
               'Science_CIE', 'Science_SEE', 'Science_Final',
               'English_CIE', 'English_SEE', 'English_Final',
               'Total', 'Average', 'Grade', 'Rank']
    
    for col_idx, header in enumerate(headers, 1):
        cell = ws.cell(row=header_row, column=col_idx)
        cell.value = header
        cell.font = Font(bold=True, color="FFFFFF", size=9)
        cell.fill = PatternFill(start_color="203864", end_color="203864", fill_type="solid")
        cell.alignment = Alignment(horizontal="center", vertical="center")
    
    # Data rows
    for row_idx, student in enumerate(students, start=header_row+1):
        row_data = [
            student['name'],
            round(student['maths_cie'], 2),
            round(student['maths_see'], 2),
            round(student['maths_final'], 2),
            round(student['science_cie'], 2),
            round(student['science_see'], 2),
            round(student['science_final'], 2),
            round(student['english_cie'], 2),
            round(student['english_see'], 2),
            round(student['english_final'], 2)
        ]
        
        # Add calculated values from dataframe
        df_row = df[df['Name'] == student['name']].iloc[0]
        row_data.extend([
            round(df_row['Total'], 2),
            df_row['Average'],
            df_row['Grade'],
            int(df_row['Rank'])
        ])
        
        for col_idx, value in enumerate(row_data, 1):
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.value = value
            cell.alignment = Alignment(horizontal="center", vertical="center")
            
            # Alternate row coloring
            if row_idx % 2 == 0:
                cell.fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
            
            # Grade coloring (column M = Grade)
            if col_idx == 13:  # Grade column
                if value == "A+":
                    cell.fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
                    cell.font = Font(bold=True, color="FFFFFF")
                elif value == "A":
                    cell.fill = PatternFill(start_color="92D050", end_color="92D050", fill_type="solid")
                    cell.font = Font(bold=True)
                elif value in ["B", "C"]:
                    cell.fill = PatternFill(start_color="FFC000", end_color="FFC000", fill_type="solid")
                elif value == "Fail":
                    cell.fill = PatternFill(start_color="FF6B6B", end_color="FF6B6B", fill_type="solid")
                    cell.font = Font(bold=True, color="FFFFFF")
    
    # Adjust column widths
    widths = [15, 10, 10, 11, 11, 11, 12, 11, 11, 12, 8, 10, 8, 6]
    for idx, width in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(idx)].width = width
    
    # Add borders
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    for row in ws.iter_rows(min_row=header_row, max_row=header_row+len(students), min_col=1, max_col=14):
        for cell in row:
            cell.border = thin_border
    
    wb.save(filename)
    messagebox.showinfo("Success", f"Excel Report Saved as:\n{filename}")
    textbox.insert("end", f"✓ Excel file saved: {filename}\n")


def save_csv():
    if len(students) == 0:
        messagebox.showerror("Error", "No Data Available")
        return

    df = create_dataframe()
    filename = f"Student_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    df.to_csv(filename, index=False)
    messagebox.showinfo("Success", f"CSV Report Saved as:\n{filename}")
    textbox.insert("end", f"✓ CSV file saved: {filename}\n")




def generate_chart_to_buffer(df, chart_type):
    """Generate a single chart and return it as BytesIO object (no file saving)"""
    sns.set_style("whitegrid")
    buffer = BytesIO()
    
    if chart_type == "average":
        fig, ax = plt.subplots(figsize=(12, 6))
        colors_bar = plt.cm.viridis(np.linspace(0, 1, len(df)))
        bars = ax.barh(df["Name"], df["Average"], color=colors_bar)
        ax.set_xlabel("Average Marks (out of 100)", fontsize=12, fontweight='bold')
        ax.set_ylabel("Students", fontsize=12, fontweight='bold')
        ax.set_title("Student Average Performance (Final Marks)", fontsize=14, fontweight='bold')
        for i, bar in enumerate(bars):
            width = bar.get_width()
            ax.text(width, bar.get_y() + bar.get_height()/2, f'{width:.1f}',
                    ha='left', va='center', fontweight='bold')
    
    elif chart_type == "grade":
        fig, ax = plt.subplots(figsize=(10, 8))
        grade_counts = df['Grade'].value_counts()
        colors_pie = ['#70AD47', '#92D050', '#FFC000', '#FF6B6B', '#C55A11']
        wedges, texts, autotexts = ax.pie(grade_counts.values, labels=grade_counts.index, autopct='%1.1f%%',
                                            colors=colors_pie[:len(grade_counts)], startangle=90, textprops={'fontsize': 11, 'fontweight': 'bold'})
        ax.set_title("Grade Distribution", fontsize=14, fontweight='bold')
    
    elif chart_type == "subject":
        fig, ax = plt.subplots(figsize=(12, 6))
        x = np.arange(len(df))
        width = 0.25
        ax.bar(x - width, df['Maths_Final'], width, label='Maths', color='#4472C4')
        ax.bar(x, df['Science_Final'], width, label='Science', color='#ED7D31')
        ax.bar(x + width, df['English_Final'], width, label='English', color='#A5A5A5')
        ax.set_xlabel("Students", fontsize=12, fontweight='bold')
        ax.set_ylabel("Final Marks (out of 100)", fontsize=12, fontweight='bold')
        ax.set_title("Subject-wise Final Marks Comparison", fontsize=14, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(df['Name'], rotation=45, ha='right')
        ax.legend()
        ax.grid(True, alpha=0.3)
    
    elif chart_type == "distribution":
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.hist(df['Average'], bins=10, color='#4472C4', edgecolor='black', alpha=0.7)
        ax.axvline(df['Average'].mean(), color='red', linestyle='--', linewidth=2, label=f'Mean: {df["Average"].mean():.2f}')
        ax.set_xlabel("Average Marks (out of 100)", fontsize=12, fontweight='bold')
        ax.set_ylabel("Frequency", fontsize=12, fontweight='bold')
        ax.set_title("Performance Distribution (Final Marks)", fontsize=14, fontweight='bold')
        ax.legend()
        ax.grid(True, alpha=0.3)
    
    elif chart_type == "ranking":
        fig, ax = plt.subplots(figsize=(10, 6))
        df_sorted = df.sort_values('Rank')
        colors_rank = plt.cm.RdYlGn_r(np.linspace(0, 1, len(df_sorted)))
        ax.barh(df_sorted['Name'], df_sorted['Total'], color=colors_rank)
        ax.set_xlabel("Total Marks (out of 300)", fontsize=12, fontweight='bold')
        ax.set_ylabel("Students", fontsize=12, fontweight='bold')
        ax.set_title("Student Rankings (By Total Final Marks)", fontsize=14, fontweight='bold')
        for i, (name, total) in enumerate(zip(df_sorted['Name'], df_sorted['Total'])):
            ax.text(total, i, f' {total:.1f}', va='center', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig(buffer, format='png', dpi=300, bbox_inches='tight')
    plt.close()
    buffer.seek(0)
    return buffer


def generate_charts(df, output_dir="./charts"):
    """Generate multiple beautiful charts"""
    os.makedirs(output_dir, exist_ok=True)
    
    sns.set_style("whitegrid")
    
    # Chart 1: Average Marks Bar Chart
    fig, ax = plt.subplots(figsize=(12, 6))
    colors_bar = plt.cm.viridis(np.linspace(0, 1, len(df)))
    bars = ax.barh(df["Name"], df["Average"], color=colors_bar)
    ax.set_xlabel("Average Marks (out of 100)", fontsize=12, fontweight='bold')
    ax.set_ylabel("Students", fontsize=12, fontweight='bold')
    ax.set_title("Student Average Performance (Final Marks)", fontsize=14, fontweight='bold')
    for i, bar in enumerate(bars):
        width = bar.get_width()
        ax.text(width, bar.get_y() + bar.get_height()/2, f'{width:.1f}',
                ha='left', va='center', fontweight='bold')
    plt.tight_layout()
    plt.savefig(f"{output_dir}/01_average_chart.png", dpi=300, bbox_inches='tight')
    plt.close()
    
    # Chart 2: Grade Distribution Pie Chart
    fig, ax = plt.subplots(figsize=(10, 8))
    grade_counts = df['Grade'].value_counts()
    colors_pie = ['#70AD47', '#92D050', '#FFC000', '#FF6B6B', '#C55A11']
    wedges, texts, autotexts = ax.pie(grade_counts.values, labels=grade_counts.index, autopct='%1.1f%%',
                                        colors=colors_pie[:len(grade_counts)], startangle=90, textprops={'fontsize': 11, 'fontweight': 'bold'})
    ax.set_title("Grade Distribution", fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(f"{output_dir}/02_grade_distribution.png", dpi=300, bbox_inches='tight')
    plt.close()
    
    # Chart 3: Subject-wise Comparison (Final Marks)
    fig, ax = plt.subplots(figsize=(12, 6))
    subjects = ['Maths', 'Science', 'English']
    x = np.arange(len(df))
    width = 0.25
    
    ax.bar(x - width, df['Maths_Final'], width, label='Maths', color='#4472C4')
    ax.bar(x, df['Science_Final'], width, label='Science', color='#ED7D31')
    ax.bar(x + width, df['English_Final'], width, label='English', color='#A5A5A5')
    
    ax.set_xlabel("Students", fontsize=12, fontweight='bold')
    ax.set_ylabel("Final Marks (out of 100)", fontsize=12, fontweight='bold')
    ax.set_title("Subject-wise Final Marks Comparison", fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(df['Name'], rotation=45, ha='right')
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{output_dir}/03_subject_comparison.png", dpi=300, bbox_inches='tight')
    plt.close()
    
    # Chart 4: Performance Distribution
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.hist(df['Average'], bins=10, color='#4472C4', edgecolor='black', alpha=0.7)
    ax.axvline(df['Average'].mean(), color='red', linestyle='--', linewidth=2, label=f'Mean: {df["Average"].mean():.2f}')
    ax.set_xlabel("Average Marks (out of 100)", fontsize=12, fontweight='bold')
    ax.set_ylabel("Frequency", fontsize=12, fontweight='bold')
    ax.set_title("Performance Distribution (Final Marks)", fontsize=14, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{output_dir}/04_distribution.png", dpi=300, bbox_inches='tight')
    plt.close()
    
    # Chart 5: Rank Distribution
    fig, ax = plt.subplots(figsize=(10, 6))
    df_sorted = df.sort_values('Rank')
    colors_rank = plt.cm.RdYlGn_r(np.linspace(0, 1, len(df_sorted)))
    ax.barh(df_sorted['Name'], df_sorted['Total'], color=colors_rank)
    ax.set_xlabel("Total Marks (out of 300)", fontsize=12, fontweight='bold')
    ax.set_ylabel("Students", fontsize=12, fontweight='bold')
    ax.set_title("Student Rankings (By Total Final Marks)", fontsize=14, fontweight='bold')
    for i, (name, total) in enumerate(zip(df_sorted['Name'], df_sorted['Total'])):
        ax.text(total, i, f' {total:.1f}', va='center', fontweight='bold')
    plt.tight_layout()
    plt.savefig(f"{output_dir}/05_ranking.png", dpi=300, bbox_inches='tight')
    plt.close()
    
    return output_dir


def save_pdf():
    if len(students) == 0:
        messagebox.showerror("Error", "No Data Available")
        return

    df = create_dataframe()
    stats = get_statistics(df)
    
    filename = f"Student_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    
    doc = SimpleDocTemplate(filename, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
    elements = []
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1F4E78'),
        spaceAfter=6,
        alignment=1,
        fontName='Helvetica-Bold'
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#4472C4'),
        spaceAfter=12,
        spaceBefore=6,
        fontName='Helvetica-Bold'
    )
    
    # Title
    elements.append(Paragraph("STUDENT PERFORMANCE REPORT", title_style))
    elements.append(Paragraph(f"<b>Generated:</b> {datetime.now().strftime('%d-%b-%Y %H:%M:%S')}", styles['Normal']))
    elements.append(Spacer(1, 0.3*inch))
    
    # Statistics Section
    elements.append(Paragraph("CLASS STATISTICS", heading_style))
    
    stat_data = [
        ["Metric", "Value"],
        ["Total Students", str(stats['total_students'])],
        ["Passed", str(stats['passed'])],
        ["Failed", str(stats['failed'])],
        ["Class Average", f"{stats['class_average']:.2f}"],
        ["Highest Score", f"{stats['highest']:.2f}"],
        ["Lowest Score", f"{stats['lowest']:.2f}"],
        ["Maths Avg", f"{stats['avg_maths']:.2f}"],
        ["Science Avg", f"{stats['avg_science']:.2f}"],
        ["English Avg", f"{stats['avg_english']:.2f}"],
    ]
    
    stat_table = Table(stat_data, colWidths=[3*inch, 2*inch])
    stat_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1F4E78')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#E7E6E6')]),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
    ]))
    
    elements.append(stat_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Add Charts
    elements.append(Paragraph("PERFORMANCE CHARTS", heading_style))
    
    chart_types = ["average", "grade", "subject", "distribution", "ranking"]
    
    for chart_type in chart_types:
        try:
            chart_buffer = generate_chart_to_buffer(df, chart_type)
            elements.append(Image(chart_buffer, width=6.5*inch, height=3.25*inch))
            elements.append(Spacer(1, 0.2*inch))
        except Exception as e:
            elements.append(Paragraph(f"<b>Error generating {chart_type} chart:</b> {str(e)}", styles['Normal']))
    
    # Page break before detailed table
    elements.append(PageBreak())
    
    # Detailed Report Section
    elements.append(Paragraph("DETAILED STUDENT PERFORMANCE", heading_style))
    
    # Create a simplified table with essential columns only
    simple_df = df[['Name', 'Maths_Final', 'Science_Final', 'English_Final', 'Total', 'Average', 'Grade', 'Rank']].copy()
    simple_df.columns = ['Name', 'Maths', 'Science', 'English', 'Total', 'Average', 'Grade', 'Rank']
    
    table_data = [simple_df.columns.tolist()] + simple_df.values.tolist()
    
    # Adjust column widths for the smaller table
    detail_table = Table(table_data, colWidths=[1.2*inch, 0.9*inch, 0.9*inch, 0.9*inch, 0.8*inch, 0.9*inch, 0.6*inch, 0.5*inch])
    detail_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1F4E78')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#D9E1F2')]),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('ROWHEIGHT', (0, 0), (-1, -1), 20),
    ]))
    
    elements.append(detail_table)
    
    # Build PDF
    doc.build(elements)
    messagebox.showinfo("Success", f"Beautiful PDF Report Saved as:\n{filename}")
    textbox.insert("end", f"✓ PDF file saved: {filename}\n")


def show_chart():
    if len(students) == 0:
        messagebox.showerror("Error", "No Data Available")
        return

    df = create_dataframe()
    
    try:
        sns.set_style("whitegrid")
        
        # Create a new window for charts
        chart_window = ctk.CTkToplevel(app)
        chart_window.title("Student Performance Charts")
        chart_window.geometry("1400x800")
        
        # Store chart references for cleanup
        figures = []
        canvases = []
        chart_buffers = {}
        chart_titles = ["Average Performance", "Grade Distribution", "Subject Comparison", "Performance Distribution", "Student Rankings"]
        chart_types = ["average", "grade", "subject", "distribution", "ranking"]
        
        # Main frame for thumbnails
        main_frame = ctk.CTkFrame(chart_window)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Title
        title_label = ctk.CTkLabel(main_frame, text="Click on any chart to expand", font=("Arial", 14, "bold"))
        title_label.pack(pady=5)
        
        # Canvas frame for thumbnails
        thumbnail_frame = ctk.CTkFrame(main_frame)
        thumbnail_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Generate all chart buffers
        for chart_type in chart_types:
            try:
                chart_buffers[chart_type] = generate_chart_to_buffer(df, chart_type)
            except Exception as e:
                print(f"Error generating {chart_type} chart: {str(e)}")
        
        # Current expanded chart tracking
        current_state = {"expanded": None, "window_active": True}
        
        def cleanup_figures():
            """Properly clean up all matplotlib figures and resources"""
            for fig in figures:
                try:
                    plt.close(fig)
                except:
                    pass
            figures.clear()
            canvases.clear()
            plt.close('all')
        
        def show_thumbnail_view():
            """Display all charts as thumbnails/grid view"""
            if not current_state["window_active"]:
                return
            
            # Clear canvas and clean up old figures
            for widget in thumbnail_frame.winfo_children():
                try:
                    widget.destroy()
                except:
                    pass
            cleanup_figures()
            
            # Create grid of charts
            charts_per_row = 3
            for idx, (chart_type, title) in enumerate(zip(chart_types, chart_titles)):
                if chart_type not in chart_buffers or not current_state["window_active"]:
                    continue
                
                # Chart container
                chart_container = ctk.CTkFrame(thumbnail_frame, fg_color="#1a1a1a", border_width=2, border_color="#4472C4")
                row = idx // charts_per_row
                col = idx % charts_per_row
                chart_container.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
                
                # Title
                chart_title = ctk.CTkLabel(chart_container, text=title, font=("Arial", 11, "bold"))
                chart_title.pack(pady=5)
                
                # Create matplotlib figure in tkinter
                fig, ax = plt.subplots(figsize=(4, 3), dpi=80)
                figures.append(fig)
                
                try:
                    canvas = FigureCanvasTkAgg(fig, master=chart_container)
                    canvases.append(canvas)
                    canvas.get_tk_widget().pack(fill="both", expand=True, padx=5, pady=5)
                    
                    # Plot chart
                    plot_chart(ax, df, chart_type)
                    fig.tight_layout()
                    canvas.draw()
                    
                    # Click handler with safety check
                    def make_click_handler(ct):
                        def on_click(event):
                            if current_state["window_active"]:
                                show_expanded_view(ct)
                        return on_click
                    
                    canvas.mpl_connect('button_press_event', make_click_handler(chart_type))
                except Exception as e:
                    print(f"Error displaying {chart_type}: {str(e)}")
                
                # Configure grid weights
                thumbnail_frame.grid_columnconfigure(col, weight=1)
            
            thumbnail_frame.grid_rowconfigure(0, weight=1)
            current_state["expanded"] = None
        
        def show_expanded_view(chart_type):
            """Display a single chart in expanded view"""
            if not current_state["window_active"]:
                return
            
            # Clear canvas and clean up old figures
            for widget in thumbnail_frame.winfo_children():
                try:
                    widget.destroy()
                except:
                    pass
            cleanup_figures()
            
            # Back button and title frame
            header_frame = ctk.CTkFrame(thumbnail_frame, fg_color="transparent")
            header_frame.pack(fill="x", padx=5, pady=5)
            
            back_btn = ctk.CTkButton(header_frame, text="← Back", command=show_thumbnail_view, width=80, fg_color="#4472C4")
            back_btn.pack(side="left", padx=5)
            
            title_idx = chart_types.index(chart_type)
            title_label = ctk.CTkLabel(header_frame, text=chart_titles[title_idx], font=("Arial", 16, "bold"))
            title_label.pack(side="left", padx=20)
            
            # Expanded chart
            expanded_frame = ctk.CTkFrame(thumbnail_frame, fg_color="#1a1a1a", border_width=2, border_color="#4472C4")
            expanded_frame.pack(fill="both", expand=True, padx=5, pady=5)
            
            fig_expanded, ax_expanded = plt.subplots(figsize=(12, 6), dpi=100)
            figures.append(fig_expanded)
            
            try:
                canvas_expanded = FigureCanvasTkAgg(fig_expanded, master=expanded_frame)
                canvases.append(canvas_expanded)
                canvas_expanded.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
                
                # Plot expanded chart
                plot_chart(ax_expanded, df, chart_type)
                fig_expanded.tight_layout()
                canvas_expanded.draw()
            except Exception as e:
                print(f"Error displaying expanded {chart_type}: {str(e)}")
            
            current_state["expanded"] = chart_type
        
        def plot_chart(ax, dataframe, chart_type):
            """Plot chart on given axes"""
            if not current_state["window_active"]:
                return
            
            sns.set_style("whitegrid")
            
            if chart_type == "average":
                colors_bar = plt.cm.viridis(np.linspace(0, 1, len(dataframe)))
                bars = ax.barh(dataframe["Name"], dataframe["Average"], color=colors_bar)
                ax.set_xlabel("Average Marks (out of 100)", fontsize=11, fontweight='bold')
                ax.set_ylabel("Students", fontsize=11, fontweight='bold')
                ax.set_title("Student Average Performance (Final Marks)", fontsize=12, fontweight='bold')
                for i, bar in enumerate(bars):
                    width = bar.get_width()
                    ax.text(width, bar.get_y() + bar.get_height()/2, f'{width:.1f}',
                            ha='left', va='center', fontweight='bold', fontsize=8)
            
            elif chart_type == "grade":
                grade_counts = dataframe['Grade'].value_counts()
                colors_pie = ['#70AD47', '#92D050', '#FFC000', '#FF6B6B', '#C55A11']
                ax.pie(grade_counts.values, labels=grade_counts.index, autopct='%1.1f%%',
                       colors=colors_pie[:len(grade_counts)], startangle=90, textprops={'fontsize': 10, 'fontweight': 'bold'})
                ax.set_title("Grade Distribution", fontsize=12, fontweight='bold')
            
            elif chart_type == "subject":
                x = np.arange(len(dataframe))
                width = 0.25
                ax.bar(x - width, dataframe['Maths_Final'], width, label='Maths', color='#4472C4')
                ax.bar(x, dataframe['Science_Final'], width, label='Science', color='#ED7D31')
                ax.bar(x + width, dataframe['English_Final'], width, label='English', color='#A5A5A5')
                ax.set_xlabel("Students", fontsize=11, fontweight='bold')
                ax.set_ylabel("Final Marks (out of 100)", fontsize=11, fontweight='bold')
                ax.set_title("Subject-wise Final Marks Comparison", fontsize=12, fontweight='bold')
                ax.set_xticks(x)
                ax.set_xticklabels(dataframe['Name'], rotation=45, ha='right', fontsize=9)
                ax.legend()
                ax.grid(True, alpha=0.3)
            
            elif chart_type == "distribution":
                ax.hist(dataframe['Average'], bins=10, color='#4472C4', edgecolor='black', alpha=0.7)
                ax.axvline(dataframe['Average'].mean(), color='red', linestyle='--', linewidth=2, 
                          label=f'Mean: {dataframe["Average"].mean():.2f}')
                ax.set_xlabel("Average Marks (out of 100)", fontsize=11, fontweight='bold')
                ax.set_ylabel("Frequency", fontsize=11, fontweight='bold')
                ax.set_title("Performance Distribution (Final Marks)", fontsize=12, fontweight='bold')
                ax.legend()
                ax.grid(True, alpha=0.3)
            
            elif chart_type == "ranking":
                df_sorted = dataframe.sort_values('Rank')
                colors_rank = plt.cm.RdYlGn_r(np.linspace(0, 1, len(df_sorted)))
                ax.barh(df_sorted['Name'], df_sorted['Total'], color=colors_rank)
                ax.set_xlabel("Total Marks (out of 300)", fontsize=11, fontweight='bold')
                ax.set_ylabel("Students", fontsize=11, fontweight='bold')
                ax.set_title("Student Rankings (By Total Final Marks)", fontsize=12, fontweight='bold')
                for i, (name, total) in enumerate(zip(df_sorted['Name'], df_sorted['Total'])):
                    ax.text(total, i, f' {total:.1f}', va='center', fontweight='bold', fontsize=9)
        
        def on_window_close():
            """Handle window close event"""
            current_state["window_active"] = False
            cleanup_figures()
            chart_window.destroy()
        
        # Set up window close handler
        chart_window.protocol("WM_DELETE_WINDOW", on_window_close)
        
        # Display thumbnail view initially
        show_thumbnail_view()
        
        textbox.insert("end", f"✓ Charts displayed in window!\n")
        
    except Exception as e:
        messagebox.showerror("Error", f"Failed to generate charts: {str(e)}")
        textbox.insert("end", f"✗ Chart error: {str(e)}\n")


def export_all():
    """Export all formats at once"""
    if len(students) == 0:
        messagebox.showerror("Error", "No Data Available")
        return

    try:
        textbox.delete("1.0", "end")
        textbox.insert("end", "Generating reports...\n")
        app.update()
        
        # Excel
        save_excel()
        app.update()
        
        # CSV
        save_csv()
        app.update()
        
        # PDF with Charts
        save_pdf()
        app.update()
        
        textbox.insert("end", "\n✓ All reports generated successfully!\n")
        messagebox.showinfo("Success", "All reports generated successfully!")
    except Exception as e:
        messagebox.showerror("Error", f"Error: {str(e)}")
        textbox.insert("end", f"\n✗ Error occurred: {str(e)}\n")


def clear_all_data():
    """Clear all student data with confirmation"""
    if len(students) == 0:
        messagebox.showwarning("Warning", "No data to clear")
        return
    
    if messagebox.askyesno("Confirm", f"Delete all {len(students)} students' data?"):
        students.clear()
        textbox.delete("1.0", "end")
        textbox.insert("end", "All data cleared successfully!\n")
        update_student_count()
        messagebox.showinfo("Success", "All data cleared")


def delete_last_student():
    """Delete the last added student"""
    if len(students) == 0:
        messagebox.showerror("Error", "No students to delete")
        return
    
    removed = students.pop()
    textbox.insert("end", f"✓ Removed: {removed['name']}\n")
    update_student_count()


def load_sample_data():
    """Load sample data for testing"""
    sample_data = [
        {'name': 'Ajith', 'maths_cie': 80, 'maths_see': 85, 'science_cie': 85, 'science_see': 95, 'english_cie': 78, 'english_see': 98},
        {'name': 'Rahul', 'maths_cie': 90, 'maths_see': 94, 'science_cie': 88, 'science_see': 88, 'english_cie': 82, 'english_see': 88},
        {'name': 'Sneha', 'maths_cie': 75, 'maths_see': 82, 'science_cie': 80, 'science_see': 84, 'english_cie': 76, 'english_see': 82},
        {'name': 'Priya', 'maths_cie': 92, 'maths_see': 98, 'science_cie': 90, 'science_see': 96, 'english_cie': 94, 'english_see': 100},
        {'name': 'Vikram', 'maths_cie': 65, 'maths_see': 70, 'science_cie': 68, 'science_see': 72, 'english_cie': 62, 'english_see': 74},
    ]
    
    for data in sample_data:
        # Convert to 50-50 scale
        maths_cie_50 = data['maths_cie'] * 0.5
        maths_see_50 = data['maths_see'] * 0.5
        science_cie_50 = data['science_cie'] * 0.5
        science_see_50 = data['science_see'] * 0.5
        english_cie_50 = data['english_cie'] * 0.5
        english_see_50 = data['english_see'] * 0.5
        
        students.append({
            'name': data['name'],
            'maths_cie': data['maths_cie'],
            'maths_see': data['maths_see'],
            'maths_cie_50': maths_cie_50,
            'maths_see_50': maths_see_50,
            'maths_final': maths_cie_50 + maths_see_50,
            'science_cie': data['science_cie'],
            'science_see': data['science_see'],
            'science_cie_50': science_cie_50,
            'science_see_50': science_see_50,
            'science_final': science_cie_50 + science_see_50,
            'english_cie': data['english_cie'],
            'english_see': data['english_see'],
            'english_cie_50': english_cie_50,
            'english_see_50': english_see_50,
            'english_final': english_cie_50 + english_see_50
        })
    
    textbox.delete("1.0", "end")
    textbox.insert("end", f"✓ Loaded {len(sample_data)} sample students!\n")
    update_student_count()
    show_report()


# -----------------------------------
# GUI WINDOW
# -----------------------------------
app = ctk.CTk()
app.title("Student Performance Analyzer - Interactive Edition")
app.geometry("1000x750")
app.grid_rowconfigure(0, weight=0)

# Header Section
header_frame = ctk.CTkFrame(app, fg_color="#1F4E78", corner_radius=0)
header_frame.pack(fill="x")

title = ctk.CTkLabel(
    header_frame,
    text="📊 Student Performance Analysis System",
    font=("Arial", 22, "bold"),
    text_color="white"
)
title.pack(pady=12)

# Counter Section
counter_frame = ctk.CTkFrame(app, fg_color="#F0F0F0")
counter_frame.pack(fill="x", padx=10, pady=5)

count_label = ctk.CTkLabel(
    counter_frame,
    text="Total Students: 0",
    font=("Arial", 12, "bold"),
    text_color="#1F4E78"
)
count_label.pack(side="left", padx=15, pady=8)

# Input Section
input_section = ctk.CTkLabel(app, text="👤 ADD NEW STUDENT (CIE: 0-100, SEE: 0-100 → Final: 0-100)", font=("Arial", 11, "bold"))
input_section.pack(pady=(15, 5))

frame = ctk.CTkFrame(app)
frame.pack(pady=5)

# Row 0: Name
ctk.CTkLabel(frame, text="Name:").grid(row=0, column=0, padx=10, pady=8, sticky="e")
name_entry = ctk.CTkEntry(frame, width=120, placeholder_text="Student name")
name_entry.grid(row=0, column=1, padx=5, pady=8)

# Maths CIE and SEE
ctk.CTkLabel(frame, text="Maths CIE:").grid(row=1, column=0, padx=10, pady=8, sticky="e")
maths_cie_entry = ctk.CTkEntry(frame, width=120, placeholder_text="0-100")
maths_cie_entry.grid(row=1, column=1, padx=5, pady=8)

ctk.CTkLabel(frame, text="Maths SEE:").grid(row=1, column=2, padx=10, pady=8, sticky="e")
maths_see_entry = ctk.CTkEntry(frame, width=120, placeholder_text="0-100")
maths_see_entry.grid(row=1, column=3, padx=5, pady=8)

# Science CIE and SEE
ctk.CTkLabel(frame, text="Science CIE:").grid(row=2, column=0, padx=10, pady=8, sticky="e")
science_cie_entry = ctk.CTkEntry(frame, width=120, placeholder_text="0-100")
science_cie_entry.grid(row=2, column=1, padx=5, pady=8)

ctk.CTkLabel(frame, text="Science SEE:").grid(row=2, column=2, padx=10, pady=8, sticky="e")
science_see_entry = ctk.CTkEntry(frame, width=120, placeholder_text="0-100")
science_see_entry.grid(row=2, column=3, padx=5, pady=8)

# English CIE and SEE
ctk.CTkLabel(frame, text="English CIE:").grid(row=3, column=0, padx=10, pady=8, sticky="e")
english_cie_entry = ctk.CTkEntry(frame, width=120, placeholder_text="0-100")
english_cie_entry.grid(row=3, column=1, padx=5, pady=8)

ctk.CTkLabel(frame, text="English SEE:").grid(row=3, column=2, padx=10, pady=8, sticky="e")
english_see_entry = ctk.CTkEntry(frame, width=120, placeholder_text="0-100")
english_see_entry.grid(row=3, column=3, padx=5, pady=8)

# Buttons Section
button_section = ctk.CTkLabel(app, text="🔧 ACTIONS", font=("Arial", 12, "bold"))
button_section.pack(pady=(12, 5))

btn_frame = ctk.CTkFrame(app)
btn_frame.pack(pady=5)

# First row
ctk.CTkButton(btn_frame, text="➕ Add Student", command=add_student, width=130, fg_color="#70AD47").grid(row=0, column=0, padx=5, pady=6)
ctk.CTkButton(btn_frame, text="📋 Show Report", command=show_report, width=130, fg_color="#4472C4").grid(row=0, column=1, padx=5, pady=6)
ctk.CTkButton(btn_frame, text="📊 Show Charts", command=show_chart, width=130, fg_color="#ED7D31").grid(row=0, column=2, padx=5, pady=6)
ctk.CTkButton(btn_frame, text="💾 Export All", command=export_all, width=130, fg_color="#7030A0").grid(row=0, column=3, padx=5, pady=6)

# Second row
ctk.CTkButton(btn_frame, text="📄 Save as Excel", command=save_excel, width=130, fg_color="#44546A").grid(row=1, column=0, padx=5, pady=6)
ctk.CTkButton(btn_frame, text="📃 Save as CSV", command=save_csv, width=130, fg_color="#44546A").grid(row=1, column=1, padx=5, pady=6)
ctk.CTkButton(btn_frame, text="📑 Save as PDF", command=save_pdf, width=130, fg_color="#44546A").grid(row=1, column=2, padx=5, pady=6)
ctk.CTkButton(btn_frame, text="🎯 Sample Data", command=load_sample_data, width=130, fg_color="#A4A4A4").grid(row=1, column=3, padx=5, pady=6)

# Third row
ctk.CTkButton(btn_frame, text="🗑️ Delete Last", command=delete_last_student, width=130, fg_color="#FF6B6B").grid(row=2, column=0, padx=5, pady=6)
ctk.CTkButton(btn_frame, text="🧹 Clear All", command=clear_all_data, width=130, fg_color="#CC0000").grid(row=2, column=1, padx=5, pady=6)

# Report Section
report_label = ctk.CTkLabel(app, text="📈 REPORT", font=("Arial", 12, "bold"))
report_label.pack(pady=(12, 5))

# Textbox with scrollbar
textbox = ctk.CTkTextbox(app, width=950, height=250, font=("Courier", 10))
textbox.pack(pady=10, padx=10)

# Footer
footer = ctk.CTkLabel(
    app,
    text="✨ Interactive Student Performance Analyzer | Version 2.0",
    font=("Arial", 9),
    text_color="gray"
)
footer.pack(pady=5)

# Run
if __name__ == "__main__":
    app.mainloop()