import pandas as pd, json, re, sys
v = pd.read_csv(sys.argv[1])

def s(x):
    if pd.isna(x): return None
    x = str(x).strip()
    return x or None

def fecha(x):
    x = s(x)
    if not x: return None
    m = re.match(r'(\d{1,2})-(\d{1,2})-(\d{4})$', x)
    if m: return f"{m[3]}-{int(m[2]):02d}-{int(m[1]):02d}"
    return x[:10]

LUGAR = {
 'Portosin': 'Portosín',
 'puerto Celeiro Viveiro': 'Puerto de Celeiro (Viveiro)',
 'Puerto de Celeiro en Viveiro': 'Puerto de Celeiro (Viveiro)',
 'antes del puerto de Celeiro Viveiro': 'Antes del puerto de Celeiro (Viveiro)',
 'roca playa as pasadas pasadas': 'Rocas cerca playa As Pasadas',
 'Rocas cerca playa as pasadas': 'Rocas cerca playa As Pasadas',
 'Playa AreaLonga (de Miguel)': 'Playa Area Longa (San Miguel de Reinante)',
 'Playa Area Longa. San Miguel de REinante': 'Playa Area Longa (San Miguel de Reinante)',
 'Playa perros cerca area longa': 'Playa de perros cerca de Area Longa',
 'playa de cariño': 'Playa de Cariño',
 'puerto de Cariño': 'Puerto de Cariño',
 'playa Louro': 'Playa Louro',
 'castro del embalse': 'Castro del embalse',
 'Curso insua de seivane': 'Curso Insua de Seivane',
}
MOMENTO = {'Amanecer':'Amanecer','Mañana':'Media mañana','Mediodía':'Mediodía','Tarde':'Media tarde',
  'Atardecer':'Anochecer','Noche':'Noche 1ª parte','Noche 1ª':'Noche 1ª parte','Noche 2ª':'Noche 2ª parte'}
TIEMPO = {'sol':'Despejado','Sol y calor':'Despejado','Soleadao 25 grados':'Despejado','Poniendose el sol':'Despejado',
  'lloviendo':'Lluvioso','Cubierto poquita niebla':'Cubierto','Algo cubierto':'Nubes y claros',
  'Nuboso 20 grados':'Cubierto','nuboso-sol':'Nubes y claros','nubes':'Nubes y claros','nuboso':'Cubierto',
  'sin viento, cubierto, oleaje 1.5 a 2 metros de ola':'Cubierto'}
EXACT_T = {'sol','lloviendo','nubes','nuboso'}
LUNA = {'Otra':'Otra','En 5 días Llena':'En 5 días Llena','En 5 días Nueva':'En 5 días Nueva',
  'Entre 5 días Nueva':'En 5 días Nueva','Justo luna llena':'En 5 días Llena'}
ENT = {'Embalse':'Embalse','Río':'Río','Mar':'Mar','Puerto':'Puerto'}
VIENTO = {'Nor-Este':'Noreste','Norte':'Norte','Sur':'Sur'}

def peso(txt, cant):
    """returns grams per piece (avg) or None"""
    t = s(txt)
    if not t: return None
    t2 = t.lower().replace(',', '.')
    vals = []
    for num, unit in re.findall(r'(\d+(?:\.\d+)?)\s*(kg|gr|g)?', t2):
        # ignore cm values
        pass
    parts = re.findall(r'(\d+(?:\.\d+)?)\s*(kg|gr|g|cm)?', t2)
    for num, unit in parts:
        if unit == 'cm': continue
        n = float(num)
        if unit == 'kg': n *= 1000
        vals.append(n)
    # catch "41cm y 43cm" pattern: '43' had cm attached individually ok
    if not vals: return None
    if '+' in t2 and len(vals) > 1:
        return round(sum(vals) / len(vals))
    return round(vals[0])

jornadas, capturas, jidx = [], [], {}
for i, r in v.iterrows():
    tiempo_raw = s(r['El tiempo'])
    temp = None
    if tiempo_raw:
        m = re.search(r'(\d+)\s*grados', tiempo_raw)
        if m: temp = int(m[1])
    notas = []
    if tiempo_raw and tiempo_raw not in EXACT_T:
        notas.append('Tiempo anotado: ' + tiempo_raw)
    luna_raw = s(r['LUNA'])
    if luna_raw == 'Justo luna llena': notas.append('Justo luna llena')
    mom_raw = s(r['Momento'])
    lugar = s(r['Lugar'])
    J = dict(
        fecha=fecha(r['Fecha']),
        lugar=LUGAR.get(lugar, lugar) if lugar else None,
        momento=MOMENTO.get(mom_raw) if mom_raw else None,
        tiempo=TIEMPO.get(tiempo_raw) if tiempo_raw else None,
        luna=LUNA.get(luna_raw) if luna_raw else None,
        entorno=ENT.get(s(r['Entorno'])),
        temperatura=temp,
        momentoMar=s(r['Momento del mar']),
        viento=VIENTO.get(s(r['Viento'])) if s(r['Viento']) else None,
        fuerzaViento=s(r['Fuerza viento']),
        notas=' · '.join(notas) or None,
    )
    key = json.dumps(J, sort_keys=True, ensure_ascii=False)
    if key not in jidx:
        jid = f"j{len(jornadas)+1:03d}"
        jidx[key] = jid
        jornadas.append(dict(id=jid, **J, origen='excel'))
    cant = int(r['Cantidad']) if not pd.isna(r['Cantidad']) else 1
    ptxt = s(r['Peso'])
    pg = peso(ptxt, cant)
    det = []
    d = s(r['Detalle cebos'])
    if d: det.append(d)
    if ptxt and (pg is None or re.search(r'cm|\+|[a-z]{4,}', ptxt.lower())):
        det.append('Peso anotado: ' + ptxt)
    cms=[float(x.replace(',','.')) for x in re.findall(r'(\d+(?:[.,]\d+)?)\s*cm',(ptxt or '').lower())]
    capturas.append(dict(
        id=f"c{i+1:03d}", jornadaId=jidx[key],
        quien=s(r['Quien']), pez=s(r['Pez']), cantidad=cant,
        tamano=s(r['Tamaño pez']), pesoG=pg, longitudCm=max(cms) if cms else None,
        cana=s(r['Caña y señuelo']), senuelo=s(r['Señuelo']), cebo=s(r['Cebo']),
        detalle=' · '.join(det) or None, origen='excel'))

out = dict(jornadas=jornadas, capturas=capturas)
json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False)
print(len(jornadas), 'jornadas', len(capturas), 'capturas', sum(c['cantidad'] for c in capturas), 'piezas')
print('sin momento', sum(1 for j in jornadas if not j['momento']), 'sin tiempo', sum(1 for j in jornadas if not j['tiempo']), 'sin lugar', sum(1 for j in jornadas if not j['lugar']))
print('both', sum(1 for c in capturas if c['senuelo'] and c['cebo']), 'none', sum(1 for c in capturas if not c['senuelo'] and not c['cebo']))
for c in capturas:
    if c['detalle'] and 'Peso' in c['detalle']: print(c['pesoG'], c['detalle'])
