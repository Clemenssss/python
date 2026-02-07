import tkinter as tk
from tkinter import filedialog
from pathlib import Path
from main import extract_tables_with_metadata, calculate_table_statistics, find_tables_with_keyword,copy_table_to_clipboard
import datetime
import webbrowser

def select_odt_file():
    root = tk.Tk()
    root.withdraw()
    file_path = filedialog.askopenfilename(
        title="Wähle eine ODT-Datei",
        filetypes=[("ODT Files", "*.odt")]
    )
    return file_path


def generate_html_report(odt_path, output_html_path):
    tables = extract_tables_with_metadata(odt_path)
    stats = calculate_table_statistics(odt_path)

    html_lines = [f"""
    <html>
    <head>
        <meta charset="utf-8">
        <title>ODT-Analyse: {Path(odt_path).name}</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 2em; }}
            table {{ border-collapse: collapse; width: 100%; margin-bottom: 2em; }}
            th, td {{ border: 1px solid #ccc; padding: 8px; text-align: left; }}
            th {{ background-color: #f2f2f2; }}
            h2 {{ margin-top: 2em; }}
        </style>
    </head>
    <body>
        <h1>ODT-Analyse: {Path(odt_path).name}</h1>
        <p>Erstellt am: {datetime.datetime.now().strftime('%d.%m.%Y %H:%M:%S')}</p>

        <h2>Übersicht</h2>
        <ul>
            <li>Gesamte Tabellen: {stats['total_tables']}</li>
            <li>Gesamte Zeilen: {stats['total_rows']}</li>
            <li>Gesamte Zellen: {stats['total_cells']}</li>
            <li>Leere Zellen: {stats['empty_cells']}</li>
            <li>Tabellen mit Header: {stats['tables_with_headers']}</li>
        </ul>
    """]

    for table in tables:
        html_lines.append(f"<h2>Tabelle: {table['name']}</h2>")
        html_lines.append("<table>")
        for row in table['rows']:
            html_lines.append("<tr>")
            for cell in row['cells']:
                content = cell['content'].replace("\n", "<br>")
                html_lines.append(f"<td>{content}</td>")
            html_lines.append("</tr>")
        html_lines.append("</table>")

    html_lines.append("</body></html>")

    with open(output_html_path, "w", encoding="utf-8") as f:
        f.write("\n".join(html_lines))

    print(f"✅ HTML-Report erstellt: {output_html_path}")
    webbrowser.open("file://" + str(output_html_path.absolute()))

if __name__ == "__main__":
    odt_file = select_odt_file()
    if not odt_file:
        print("❌ Keine Datei ausgewählt.")
    else:
        output_file = Path(odt_file).with_suffix(".html")
        generate_html_report(odt_file, output_file)
        copy_table_to_clipboard(odt_file)