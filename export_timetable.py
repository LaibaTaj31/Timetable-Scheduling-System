
from tkinter import filedialog, messagebox

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer
)

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet


HEADERS = [
    "Subject Code",
    "Subject Name",
    "Exam Date",
    "Exam Time",
    "Room",
    "Students"
]


# Get timetable data from GUI

def get_timetable_data(table):

    return [
        table.item(item, "values")
        for item in table.get_children()
    ]


# Export timetable to Excel

def export_excel(table, algorithm):

    rows = get_timetable_data(table)

    if not rows:

        messagebox.showwarning(
            "Warning",
            "Generate timetable first."
        )

        return

    path = filedialog.asksaveasfilename(
        defaultextension=".xlsx",
        initialfile="ExamEase_Timetable.xlsx",
        filetypes=[("Excel Files", "*.xlsx")]
    )

    if not path:
        return

    try:

        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Exam Timetable"

        sheet.merge_cells("A1:F1")
        sheet["A1"] = "NAMAL UNIVERSITY"
        sheet["A1"].font = Font(
            size=20,
            bold=True,
            color="14283F"
        )

        sheet["A1"].alignment = Alignment(
            horizontal="center"
        )

        sheet.merge_cells("A2:F2")
        sheet["A2"] = "ExamEase - Examination Date Sheet"

        sheet["A2"].font = Font(
            size=14,
            bold=True
        )

        sheet["A2"].alignment = Alignment(
            horizontal="center"
        )

        sheet.merge_cells("A3:F3")
        sheet["A3"] = "Algorithm: " + algorithm

        sheet.append([])
        sheet.append(HEADERS)

        for cell in sheet[5]:

            cell.fill = PatternFill(
                "solid",
                fgColor="14283F"
            )

            cell.font = Font(
                bold=True,
                color="FFFFFF"
            )

            cell.alignment = Alignment(
                horizontal="center"
            )

        for row in rows:

            sheet.append(
                list(row[:5]) + [int(row[5])]
            )

        for row in sheet.iter_rows(
            min_row=6,
            max_col=6
        ):

            for cell in row:

                cell.alignment = Alignment(
                    horizontal="center",
                    vertical="center"
                )

                if cell.row % 2 == 0:

                    cell.fill = PatternFill(
                        "solid",
                        fgColor="E8F0FA"
                    )

            sheet.row_dimensions[row[0].row].height = 25

        widths = {
            "A": 18,
            "B": 32,
            "C": 18,
            "D": 28,
            "E": 15,
            "F": 15
        }

        for column, width in widths.items():

            sheet.column_dimensions[column].width = width

        sheet.freeze_panes = "A6"

        workbook.save(path)

        messagebox.showinfo(
            "Success",
            "Timetable exported to Excel successfully!"
        )

    except Exception as error:

        messagebox.showerror(
            "Export Error",
            str(error)
        )


# Export timetable to PDF

def export_pdf(table, algorithm):

    rows = get_timetable_data(table)

    if not rows:

        messagebox.showwarning(
            "Warning",
            "Generate timetable first."
        )

        return

    path = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        initialfile="ExamEase_Timetable.pdf",
        filetypes=[("PDF Files", "*.pdf")]
    )

    if not path:
        return

    try:

        document = SimpleDocTemplate(
            path,
            pagesize=landscape(A4),
            rightMargin=35,
            leftMargin=35,
            topMargin=35,
            bottomMargin=35
        )

        styles = getSampleStyleSheet()

        elements = []

        elements.append(
            Paragraph(
                "NAMAL UNIVERSITY",
                styles["Title"]
            )
        )

        elements.append(
            Paragraph(
                "ExamEase - Examination Date Sheet",
                styles["Heading2"]
            )
        )

        elements.append(
            Paragraph(
                "Scheduling Algorithm: " + algorithm,
                styles["Normal"]
            )
        )

        elements.append(Spacer(1, 20))

        data = [HEADERS]

        for row in rows:

            data.append(list(row))

        pdf_table = Table(
            data,
            colWidths=[90, 185, 100, 150, 70, 70],
            repeatRows=1
        )

        pdf_table.setStyle(
            TableStyle([

                (
                    "BACKGROUND",
                    (0, 0), (-1, 0),
                    colors.HexColor("#14283F")
                ),

                (
                    "TEXTCOLOR",
                    (0, 0), (-1, 0),
                    colors.white
                ),

                (
                    "FONTNAME",
                    (0, 0), (-1, 0),
                    "Helvetica-Bold"
                ),

                (
                    "ALIGN",
                    (0, 0), (-1, -1),
                    "CENTER"
                ),

                (
                    "VALIGN",
                    (0, 0), (-1, -1),
                    "MIDDLE"
                ),

                (
                    "FONTSIZE",
                    (0, 0), (-1, -1),
                    9
                ),

                (
                    "BOTTOMPADDING",
                    (0, 0), (-1, -1),
                    12
                ),

                (
                    "TOPPADDING",
                    (0, 0), (-1, -1),
                    12
                ),

                (
                    "ROWBACKGROUNDS",
                    (0, 1), (-1, -1),
                    [
                        colors.white,
                        colors.HexColor("#E8F0FA")
                    ]
                ),

                (
                    "GRID",
                    (0, 0), (-1, -1),
                    0.5,
                    colors.HexColor("#CBD5E1")
                )

            ])
        )

        elements.append(pdf_table)
        elements.append(Spacer(1, 25))

        elements.append(
            Paragraph(
                "Automatically generated by ExamEase",
                styles["Normal"]
            )
        )

        document.build(elements)

        messagebox.showinfo(
            "Success",
            "Timetable exported to PDF successfully!"
        )

    except Exception as error:

        messagebox.showerror(
            "Export Error",
            str(error)
        )
