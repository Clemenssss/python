#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tidify.py
Full  -> Strg-C
Daily -> Strg-V
"""
import pandas as pd
import io
import pyperclip as pc

# ------------------------------------------------------------------
# 1) Zwischenablage einlesen
# ------------------------------------------------------------------
raw = pc.paste()
df = pd.read_csv(io.StringIO(raw), sep='\t')   # Google/Excel TSV
df.columns = [c.strip() for c in df.columns]

# --- Scheitel sauber numerisch machen --------------------------------
df['Scheitel'] = (df['Scheitel']
                  .astype(str)
                  .str.replace(',', '.', regex=False)
                  .astype(float))

# ------------------------------------------------------------------
# 2) Datum+Zeit zusammenbauen
# ------------------------------------------------------------------
df['Datetime'] = pd.to_datetime(df['Datum'].astype(str) + ' ' + df['Uhrzeit'].astype(str),
                                dayfirst=True)
df['Day']  = df['Datetime'].dt.date
df['Time'] = df['Datetime'].dt.strftime('%H:%M')
df['Type'] = df['H/N'].str.upper()
df['Nr']   = df.groupby(['Day', 'Type']).cumcount() + 1

# ------------------------------------------------------------------
# 3) Pivot Zeit / Scheitel
# ------------------------------------------------------------------
p_time = (df.pivot_table(index='Day', columns=['Type', 'Nr'], values='Time', aggfunc='first')
          .reindex(columns=[('H', 1), ('H', 2), ('N', 1), ('N', 2)]))
p_wert = (df.pivot_table(index='Day', columns=['Type', 'Nr'], values='Scheitel', aggfunc='first')
          .reindex(columns=[('H', 1), ('H', 2), ('N', 1), ('N', 2)]))

# ------------------------------------------------------------------
# 4) End-Tabelle
# ------------------------------------------------------------------
out = pd.DataFrame(index=p_time.index)
out['Datum'] = pd.to_datetime(out.index).strftime('%d.%m.%Y')

# Wochentag (lang) auf Deutsch
out['Wochentag'] = pd.to_datetime(out.index).strftime('%A').str.capitalize()
# Falls du die englischen Wochentage in deutscher Reihenfolge willst:
# mapping für deutsche Bezeichnung
de_day = {'Monday': 'Montag', 'Tuesday': 'Dienstag', 'Wednesday': 'Mittwoch',
          'Thursday': 'Donnerstag', 'Friday': 'Freitag', 'Saturday': 'Samstag',
          'Sunday': 'Sonntag'}
out['Wochentag'] = pd.to_datetime(out.index).strftime('%A').map(de_day)

cols = ['Wochentag', 'Datum']
for (t, n) in [('H', 1), ('H', 2), ('N', 1), ('N', 2)]:
    prefix = f'HW{n}' if t == 'H' else f'NW{n}'
    cols += [f'{prefix}_Zeit', f'{prefix}_m']
    out[f'{prefix}_Zeit'] = p_time[(t, n)]
    out[f'{prefix}_m']    = p_wert[(t, n)].round(2)

out = out.reindex(columns=cols)

# ------------------------------------------------------------------
# 5) Komma-Dezimalzeichen & TSV in Zwischenablage
# ------------------------------------------------------------------
# Dezimal-Komma für deutsche Zwischenablage
out_str = out.to_csv(sep='\t', index=False, decimal=',')
pc.copy(out_str)
print('fertig – Tages-Tabelle liegt in der Zwischenablage (Strg-V in Daily)')