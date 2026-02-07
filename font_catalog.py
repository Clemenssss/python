#!/usr/bin/env python3
"""
Script to generate an ODT document listing all available system fonts
with their variants (bold, italic, etc.) and Lorem Ipsum sample text.
"""

import os
# import subprocess
from odf.opendocument import OpenDocumentText
# from odf.style import Style, TextProperties, ParagraphProperties
from odf.style import Style, TextProperties
# from odf.text import P, Span
from odf.text import P
import matplotlib.font_manager as fm

def get_system_fonts():
    """
    Sammelt alle verfügbaren System-Fonts mit ihren Eigenschaften.
    Gibt eine Liste von Dictionaries zurück mit Font-Informationen.
    """
    fonts = []
    seen = set()  # Um Duplikate zu vermeiden
    
    # Alle verfügbaren Fonts über matplotlib.font_manager abrufen
    font_list = fm.fontManager.ttflist
    
    for font in font_list:
        # Eindeutiger Schlüssel für diese Font-Variante
        key = (font.name, font.weight, font.style)
        
        if key not in seen:
            seen.add(key)
            fonts.append({
                'name': font.name,
                'weight': font.weight,  # z.B. 400 (normal), 700 (bold)
                'style': font.style,    # z.B. 'normal', 'italic', 'oblique'
                'fname': font.fname     # Pfad zur Font-Datei
            })
    
    # Sortieren nach Font-Name und dann nach Eigenschaften
    fonts.sort(key=lambda x: (x['name'].lower(), x['weight'], x['style']))
    
    return fonts

def get_variant_description(weight, style):
    """
    Erstellt eine lesbare Beschreibung der Font-Variante.
    """
    variants = []
    
    # Weight beschreiben
    if weight >= 700:
        variants.append("Bold")
    elif weight <= 300:
        variants.append("Light")
    elif weight != 400:
        variants.append(f"Weight-{weight}")
    
    # Style beschreiben
    if style == 'italic':
        variants.append("Italic")
    elif style == 'oblique':
        variants.append("Oblique")
    
    if not variants:
        return "Regular"
    
    return " ".join(variants)

def create_odt_document(fonts, output_path):
    """
    Erstellt ein ODT-Dokument mit allen Fonts und ihren Varianten.
    """
    doc = OpenDocumentText()
    
    # Lorem Ipsum Text (80 Zeichen)
    lorem_ipsum = "Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempo"
    
    print(f"Erzeuge ODT-Dokument mit {len(fonts)} Font-Varianten...")
    
    for idx, font_info in enumerate(fonts):
        font_name = font_info['name']
        weight = font_info['weight']
        style_name = font_info['style']
        variant = get_variant_description(weight, style_name)
        
        # Style für diesen Font erstellen
        style_id = f"font_style_{idx}"
        font_style = Style(name=style_id, family="paragraph")
        
        # Text-Eigenschaften setzen
        text_props = TextProperties()
        text_props.setAttribute('fontfamily', font_name)
        text_props.setAttribute('fontfamilygeneric', 'swiss')
        text_props.setAttribute('fontpitch', 'variable')
        
        # Weight setzen
        if weight >= 700:
            text_props.setAttribute('fontweight', 'bold')
        elif weight <= 300:
            text_props.setAttribute('fontweight', '300')
        
        # Style setzen
        if style_name == 'italic' or style_name == 'oblique':
            text_props.setAttribute('fontstyle', 'italic')
        
        text_props.setAttribute('fontsize', '11pt')
        
        font_style.addElement(text_props)
        doc.automaticstyles.addElement(font_style)
        
        # Absatz mit Font-Name und Variante
        p = P(stylename=font_style)
        p.addText(f"{font_name} ({variant}): {lorem_ipsum}")
        doc.text.addElement(p)
        
        # Fortschrittsanzeige
        if (idx + 1) % 50 == 0:
            print(f"  {idx + 1}/{len(fonts)} Fonts verarbeitet...")
    
    # Dokument speichern
    doc.save(output_path)
    print(f"\nDokument erfolgreich gespeichert: {output_path}")
    print(f"Absoluter Pfad: {os.path.abspath(output_path)}")
    print(f"Anzahl der Font-Varianten: {len(fonts)}")

def main():
    # Ausgabedatei
    output_file = "/mnt/user-data/outputs/font_catalog.odt"
    
    # Sicherstellen, dass das Ausgabeverzeichnis existiert
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    print("Sammle verfügbare System-Fonts...")
    fonts = get_system_fonts()
    
    if not fonts:
        print("FEHLER: Keine Fonts gefunden!")
        return 1
    
    print(f"Gefunden: {len(fonts)} Font-Varianten")
    
    # ODT-Dokument erstellen
    create_odt_document(fonts, output_file)
    
    return 0

if __name__ == "__main__":
    exit(main())
