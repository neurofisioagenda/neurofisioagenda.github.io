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
def cal(fich,nombre,evs,avisos):
    L=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Neurofisio Agenda//ES','CALSCALE:GREGORIAN','METHOD:PUBLISH','X-WR-CALNAME:'+nombre,'NAME:'+nombre,'X-WR-TIMEZONE:Europe/Madrid','REFRESH-INTERVAL;VALUE=DURATION:P1D','X-PUBLISHED-TTL:P1D']
    n=0
    for e in evs:
        for p in e['plazos']:
            if p['fecha']<J['revisado'] :continue
            L+=vev(f"{e['id']}-{p['tipo']}-{f(p['fecha'])}",p['fecha'],p['fecha'],f"{p['texto']}: {e['nombre']}",e,avisos);n+=1
        if e['ini'] and (e['fin'] or e['ini'])>=J['revisado']:
            L+=vev(e['id'],e['ini'],e['fin'] or e['ini'],e['nombre'],e,[]);n+=1
    open(fich,'w',encoding='utf-8',newline='').write('\r\n'.join(map(corta,L+['END:VCALENDAR']))+'\r\n');print(fich,n)
cal('agenda.ics','Neurofisio Agenda 2027',J['eventos'],P[:1])
cal('espana.ics','Neurofisio Agenda 2027 (España)',[e for e in J['eventos'] if e['zona']=='España'],P)
