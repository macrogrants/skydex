"""Convert an ADES PSV file (header blocks + data tables) to ADES XML and validate it against the IAU ADES
submit.xsd schema with lxml. Usage: psv_to_xml_validate.py file.psv submit.xsd out.xml"""
import sys
from lxml import etree
lines = open(sys.argv[1]).read().splitlines()
root = etree.Element('ades', version='2022')
block = None; ctx = None; sect = None; sub = None; cols = None
for ln in lines:
    if ln.startswith('# version'): continue
    if ln.startswith('# '):
        if block is None or cols is not None:
            block = etree.SubElement(root, 'obsBlock'); ctx = etree.SubElement(block, 'obsContext'); cols = None; data = None
        sect = etree.SubElement(ctx, ln[2:].strip()); sub = None
        continue
    if ln.startswith('! '):
        k, v = ln[2:].split(' ', 1)
        if sect.tag in ('observers', 'measurers'):
            etree.SubElement(sect, k).text = v.strip()
        else:
            etree.SubElement(sect, k).text = v.strip()
        continue
    if '|' in ln and cols is None:
        cols = [c.strip() for c in ln.split('|')]; data = etree.SubElement(block, 'obsData'); continue
    if '|' in ln:
        vals = [v.strip() for v in ln.split('|')]
        o = etree.SubElement(data, 'optical')
        for c, v in zip(cols, vals):
            if v != '': etree.SubElement(o, c).text = v
xml = etree.tostring(root, pretty_print=True, xml_declaration=True, encoding='UTF-8')
open(sys.argv[3], 'wb').write(xml)
schema = etree.XMLSchema(etree.parse(sys.argv[2]))
doc = etree.fromstring(xml)
ok = schema.validate(doc)
print('valid' if ok else 'INVALID', len(doc.findall('.//optical')), 'observations,', len(doc.findall('obsBlock')), 'blocks')
for e in schema.error_log: print(e.line, e.message)
