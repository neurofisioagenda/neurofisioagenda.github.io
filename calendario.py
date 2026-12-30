# Genera agenda.ics y espana.ics a partir de eventos.json. Uso: python3 calendario.py
import json,datetime as d
J=json.load(open('eventos.json',encoding='utf-8'))
esc=lambda s:str(s).replace('\\','\\\\').replace(';','\\;').replace(',','\\,').replace('\n','\\n')
def corta(l):
    o=[];b=b''
    for c in l:
        k=c.encode()
        if len(b)+len(k)>(74 if o else 75):o.append(b.decode());b=b''
        b+=k
    o.append(b.decode());return '\r\n '.join(o)
f=lambda s:s.replace('-','')
sig=lambda s:(d.date.fromisoformat(s)+d.timedelta(1)).strftime('%Y%m%d')
def vev(uid,ini,fin,tit,e,alarmas):
    des='\n'.join(x for x in(e['nombre'],e.get('precio',''),e.get('nota',''),'Confirma siempre en la web oficial: '+e['url']) if x)
    L=['BEGIN:VEVENT',f'UID:{uid}@neurofisioagenda.github.io',f'DTSTAMP:{f(J["revisado"])}T000000Z',f'DTSTART;VALUE=DATE:{f(ini)}',f'DTEND;VALUE=DATE:{sig(fin)}','SUMMARY:'+esc(tit),'DESCRIPTION:'+esc(des),'URL:'+e['url'],'TRANSP:TRANSPARENT']
    if e.get('tipo')!='beca':L.append('LOCATION:'+esc(e['lugar']))
    # Los avisos llegan a las 9:00
    for t,m in alarmas:L+=['BEGIN:VALARM','ACTION:DISPLAY','DESCRIPTION:'+esc(tit),'TRIGGER:'+t,'END:VALARM']
    return L+['END:VEVENT']
P=[('-P6DT15H',7),('-PT15H',1)]
# Pocos avisos: una semana antes de cada plazo; el de España, también el día antes. Los congresos en sí no avisan
# Novedades: un solo aviso por semana, el miércoles a las 9:00, con lo que lleve «alta» y tenga fecha confirmada
MES='enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()
dm=lambda x:f'{x.day} de {MES[x.month-1]}'
def cuando(e):
    if e.get('cuando'):return e['cuando']
    if e['ini']:
        a,b=(d.date.fromisoformat(x) for x in(e['ini'],e['fin'] or e['ini']))
        return dm(a) if a==b else f'{a.day}–{dm(b)}' if a.month==b.month else f'{dm(a)} – {dm(b)}'
    p=min(e['plazos'],key=lambda p:p['fecha']);return f"{p['texto']}: {dm(d.date.fromisoformat(p['fecha']))}"
def miercoles(alta):
    x=d.date.fromisoformat(alta)+d.timedelta(2);return x+d.timedelta((2-x.weekday())%7)
def novedades(evs):
    G={}
    for e in evs:
        if e.get('alta') and (e['ini'] or e['plazos']) and (d.date.fromisoformat(J['revisado'])-d.date.fromisoformat(e['alta'])).days<=14:G.setdefault(miercoles(e['alta']),[]).append(e)
    L=[]
    for dia,g in sorted(G.items()):
        nb=sum(e.get('tipo')=='beca' for e in g);ne=len(g)-nb
        n=lambda k,s:f"{k} {s}{'' if k==1 else 's'}"
        tit=f"Nuevo en la agenda: {g[0]['nombre']}, {cuando(g[0])}" if len(g)==1 else 'Nuevo en la agenda: '+' y '.join(x for x in(ne and n(ne,'evento'),nb and n(nb,'beca')) if x)
        des='\n\n'.join(f"{e['nombre']}\n{cuando(e)}\n{e['url']}" for e in g)+'\n\nConfirma siempre en la web oficial.'
        s=dia.isoformat()
        L+=['BEGIN:VEVENT',f'UID:novedades-{f(s)}@neurofisioagenda.github.io',f'DTSTAMP:{f(J["revisado"])}T000000Z',f'DTSTART;VALUE=DATE:{f(s)}',f'DTEND;VALUE=DATE:{sig(s)}','SUMMARY:'+esc(tit),'DESCRIPTION:'+esc(des),'URL:https://neurofisioagenda.github.io/','TRANSP:TRANSPARENT','BEGIN:VALARM','ACTION:DISPLAY','DESCRIPTION:'+esc(tit),'TRIGGER:PT9H','END:VALARM','END:VEVENT']
    return L
def cal(fich,nombre,evs,avisos):
    L=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Neurofisio Agenda//ES','CALSCALE:GREGORIAN','METHOD:PUBLISH','X-WR-CALNAME:'+nombre,'NAME:'+nombre,'X-WR-TIMEZONE:Europe/Madrid','REFRESH-INTERVAL;VALUE=DURATION:P1D','X-PUBLISHED-TTL:P1D']
    n=0
    for e in evs:
        for p in e['plazos']:
            if p['fecha']<J['revisado'] :continue
            L+=vev(f"{e['id']}-{p['tipo']}-{f(p['fecha'])}",p['fecha'],p['fecha'],f"{p['texto']}: {e['nombre']}",e,avisos);n+=1
        if e['ini'] and (e['fin'] or e['ini'])>=J['revisado']:
            fin=e['fin'] or e['ini'];tit=e['nombre']
            # Los cursos de más de 14 días llenarían el calendario: solo se marca el día en que empiezan
            if (d.date.fromisoformat(fin)-d.date.fromisoformat(e['ini'])).days>14:
                if e['ini']<J['revisado']:continue
                fin=e['ini'];tit='Empieza: '+tit
            L+=vev(e['id'],e['ini'],fin,tit,e,[]);n+=1
    v=novedades(evs);L+=v;n+=v.count('BEGIN:VEVENT')
    open(fich,'w',encoding='utf-8',newline='').write('\r\n'.join(map(corta,L+['END:VCALENDAR']))+'\r\n');print(fich,n)
cal('agenda.ics','Neurofisio Agenda 2027',J['eventos'],P[:1])
cal('espana.ics','Neurofisio Agenda 2027 (España)',[e for e in J['eventos'] if e['zona']=='España'],P)
