"""Refresh native categorical and scatter chart caches, labels and multi-select ranks.

Only reads edited workbook source cells identified in its manifest. Does not
recompute counts, Base, proportions or statistics. Always writes a new workbook.
"""
from __future__ import annotations
import argparse,copy,json,math,re,hashlib,posixpath
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from lxml import etree as ET
S="http://schemas.openxmlformats.org/spreadsheetml/2006/main"
C="http://schemas.openxmlformats.org/drawingml/2006/chart"
R="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS={'s':S,'c':C,'r':R}
def n(v): return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)

def reference_cells(text):
    match=re.fullmatch(r"(?:'((?:[^']|'')+)'|([^!]+))!\$?([A-Za-z]+)\$?(\d+)(?::\$?([A-Za-z]+)\$?(\d+))?",text or '')
    if not match: raise ValueError('无法核对图表辅助引用：'+str(text))
    quoted,plain,c1,r1,c2,r2=match.groups();sheet=quoted.replace("''", "'") if quoted is not None else plain
    def col(label):
        result=0
        for x in label.upper():result=result*26+ord(x)-64
        return result
    def label(number):
        result=''
        while number:number,rem=divmod(number-1,26);result=chr(65+rem)+result
        return result
    a,b,x,y=col(c1),col(c2 or c1),int(r1),int(r2 or r1)
    if b<a or y<x or (a!=b and x!=y):raise ValueError('辅助引用不是单列或单行：'+text)
    return sheet,[label(c)+str(r) for r in range(x,y+1) for c in range(a,b+1)]

def formula_sources(text):
    """Find scalar sheet references without treating quoted suffixes as code."""
    text=re.sub(r'"(?:[^"]|"")*"','',text or '')
    pattern=r"(?:'((?:[^']|'')+)'|([^'!()\s,+*/^&=<>]+))!\$?([A-Za-z]+)\$?(\d+)(:\$?[A-Za-z]+\$?\d+)?"
    sources=set()
    for match in re.finditer(pattern,text):
        quoted,plain,col,row,range_tail=match.groups()
        if range_tail: raise ValueError('辅助回链含范围，须重制清单：'+text)
        sources.add(((quoted.replace("''", "'") if quoted is not None else plain).lstrip('='),col.upper()+row))
    return sources

def axis_contract(chart,root):
    """Separate semantic value limits from the existing display-axis bounds."""
    unit=str(chart.get('unit') or '')
    if not unit:
        match=re.search(r'单位[：:]\s*([^；;\n]+)',str(chart.get('metadata','')))
        unit=match.group(1).strip() if match else ''
    domain=chart.get('axis_domain')
    if domain is not None and domain not in ('proportion','score','nps','numeric'):
        raise ValueError('未知axis_domain：'+str(domain))
    percent_stacked=any(x.get('val')=='percentStacked' for x in root.findall('.//c:grouping',NS))
    if domain is None:
        if percent_stacked or '%' in unit or '％' in unit: domain='proportion'
        elif 'NPS' in unit.upper(): domain='nps'
        elif '分' in unit and re.search(r'\d\s*[—–~～至-]\s*\d',unit): domain='score'
    limits=chart.get('axis_limits')
    if limits is not None:
        if not isinstance(limits,(list,tuple)) or len(limits)!=2 or not all(n(v) for v in limits) or limits[0]>=limits[1]:
            raise ValueError('axis_limits须为有限且递增的两个数：'+str(limits))
        limits=list(limits)
    elif domain=='proportion': limits=[0,1]
    elif domain=='nps': limits=[-100,100]
    elif domain=='score':
        match=re.search(r'(-?\d+(?:\.\d+)?)\s*[—–~～至-]\s*(-?\d+(?:\.\d+)?)',unit)
        if match: limits=[float(match.group(1)),float(match.group(2))]
    if percent_stacked:
        if domain!='proportion' or limits!=[0,1]:
            raise ValueError('100%结构图须保留比例语义及0—1边界')
        limits=[0,1]
    axes=root.findall('.//c:valAx',NS)
    bounds=[]
    for axis in axes:
        scaling=axis.find('c:scaling',NS)
        lo=scaling.find('c:min',NS) if scaling is not None else None
        hi=scaling.find('c:max',NS) if scaling is not None else None
        bounds.append((float(lo.get('val')) if lo is not None else None,
                       float(hi.get('val')) if hi is not None else None))
    explicit=chart.get('axis_group')
    if explicit is not None and (not isinstance(explicit,str) or not explicit.strip()):
        raise ValueError('axis_group须为非空的共同刻度组名称')
    group=explicit or repr((chart.get('question'),chart.get('dimension'),unit,domain,tuple(bounds)))
    return {'domain':domain,'limits':limits,'unit':unit,'percent_stacked':percent_stacked,
            'axes':axes,'bounds':bounds,'group':group,'explicit_group':explicit is not None}

def set_axis_bound(axis,tag,value):
    scaling=axis.find('c:scaling',NS)
    if scaling is None: raise ValueError('图表缺少数值轴scaling，须按制作方案重制')
    node=scaling.find('c:'+tag,NS)
    if node is None:
        node=ET.Element('{'+C+'}'+tag)
        before=('min','extLst') if tag=='max' else ('extLst',)
        index=next((i for i,x in enumerate(scaling) if ET.QName(x).localname in before),len(scaling))
        scaling.insert(index,node)
    node.set('val',str(value))

def set_scatter_major_unit(axis,limits):
    """Choose a 1/2/5 step for about five intervals after axis expansion."""
    node=axis.find('c:majorUnit',NS)
    old=float(node.get('val')) if node is not None else None
    raw=(limits[1]-limits[0])/5;scale=10**math.floor(math.log10(raw))
    step=float(format(next(x*scale for x in (1,2,5,10) if x*scale>=raw-abs(raw)*1e-12),'.12g'))
    if node is None:
        node=ET.Element('{'+C+'}majorUnit')
        index=next((i for i,x in enumerate(axis) if ET.QName(x).localname in ('minorUnit','dispUnits','extLst')),len(axis))
        axis.insert(index,node)
    node.set('val',str(step))
    return old,step

def scatter_contract(chart,root):
    """Map both numerical axes by scatter axId order, never cat/val fallbacks."""
    scatter=root.find('.//c:scatterChart',NS)
    if scatter is None or root.find('.//c:catAx',NS) is not None:
        raise ValueError('scatter清单须对应原生双数值轴散点图')
    ids=[node.get('val') for node in scatter.findall('c:axId',NS)]
    axes={node.find('c:axId',NS).get('val'):node for node in root.findall('.//c:valAx',NS)}
    if len(ids)!=2 or len(set(ids))!=2 or set(ids)!=set(axes):
        raise ValueError('散点图须有可唯一对应的X/Y两个数值轴')
    declared=chart.get('scatter_axes')
    if not isinstance(declared,dict) or set(declared)!= {'x','y'}:
        raise ValueError('scatter_axes须分别声明x/y数值范围')
    result={}
    for role,identifier in zip(('x','y'),ids):
        spec=declared[role]
        limits=spec.get('limits',[spec.get('min'),spec.get('max')])
        if not isinstance(limits,(list,tuple)) or len(limits)!=2 or not all(n(v) for v in limits) or limits[0]>=limits[1]:
            raise ValueError('scatter '+role+'轴范围须为有限递增数值')
        display=[spec.get('min',limits[0]),spec.get('max',limits[1])]
        if not all(n(v) for v in display) or display[0]>=display[1] or display[0]<limits[0]-1e-12 or display[1]>limits[1]+1e-12:
            raise ValueError('scatter '+role+'显示轴须在语义边界内且有限递增')
        axis=axes[identifier];scaling=axis.find('c:scaling',NS)
        bounds=[scaling.find('c:'+tag,NS) if scaling is not None else None for tag in ('min','max')]
        try:actual=[float(node.get('val')) for node in bounds]
        except (TypeError,ValueError,AttributeError):raise ValueError('scatter '+role+'轴须有明确有效的数值边界')
        if not all(n(v) for v in actual) or actual[0]>=actual[1] or any(abs(a-b)>1e-12 for a,b in zip(actual,display)):
            raise ValueError('scatter '+role+'实际轴范围无效或与清单不一致')
        result[role]={'axis':axis,'limits':list(limits),'bounds':display,'axis_id':identifier}
    return result

def refresh(input_path,output_path,manifest_path,output_manifest=None):
    input_path=Path(input_path).resolve(); output_path=Path(output_path).resolve(); manifest_path=Path(manifest_path).resolve()
    output_manifest=(Path(output_manifest) if output_manifest else output_path.with_name(output_path.stem+'_图表清单.json')).resolve()
    if input_path==output_path or output_path.exists(): raise FileExistsError('另存为一个尚不存在的新文件，保留输入版本：'+str(output_path))
    if output_manifest in (input_path,manifest_path,output_path) or output_manifest.exists(): raise FileExistsError('图表清单须另存为一个尚不存在的新文件：'+str(output_manifest))
    manifest=json.loads(manifest_path.read_text(encoding='utf-8-sig'))
    with ZipFile(input_path) as z: parts={k:z.read(k) for k in z.namelist()}
    wb=ET.fromstring(parts['xl/workbook.xml']); rels=ET.fromstring(parts['xl/_rels/workbook.xml.rels'])
    target={r.get('Id'):posixpath.normpath('xl/'+r.get('Target').lstrip('/')) if not r.get('Target').startswith('/') else r.get('Target').lstrip('/') for r in rels}
    sheets={s.get('name'):target[s.get('{'+R+'}id')] for s in wb.find('s:sheets',NS)}
    strings=[]
    if 'xl/sharedStrings.xml' in parts:
        strings=[''.join(t.itertext()) for t in ET.fromstring(parts['xl/sharedStrings.xml']).findall('s:si',NS)]
    roots={name:ET.fromstring(parts[path]) for name,path in sheets.items()}
    maps={name:{c.get('r'):c for c in root.findall('.//s:sheetData/s:row/s:c',NS)} for name,root in roots.items()}
    def value(sheet,addr):
        c=maps[sheet].get(addr)
        if c is None: return None
        v=c.find('s:v',NS)
        if c.get('t')=='inlineStr': return ''.join(c.find('s:is',NS).itertext())
        if v is None or v.text is None: return None
        if c.get('t')=='s': return strings[int(v.text)]
        if c.get('t')=='e': raise ValueError('源单元格含Excel错误，须先修复或重算：'+sheet+'!'+addr+' = '+v.text)
        if c.get('t') in ('str','b'): return v.text
        try:
            x=float(v.text); return int(x) if x.is_integer() else x
        except ValueError: return v.text
    def numeric_value(sheet,addr):
        v=value(sheet,addr)
        if v is not None and not n(v): raise ValueError('数值源不是有限数值，须先核对或重算：'+sheet+'!'+addr+' = '+repr(v))
        return v
    def numeric_link_value(link):
        v=numeric_value(link['source_sheet'],link['source_cell'])
        transform=link.get('transform')
        if transform is None:return v
        if transform!='abs':raise ValueError('未知数值变换：'+str(transform))
        if not n(v) or v < -1-1e-12 or v > 1e-12:
            raise ValueError('Kano原Worse须在[-1,0]：'+link['source_sheet']+'!'+link['source_cell'])
        return abs(v)
    def set_helper(sheet,addr,formula,v):
        c=maps[sheet][addr]
        for child in list(c):
            if child.tag in ('{'+S+'}f','{'+S+'}v','{'+S+'}is'): c.remove(child)
        if v is None:
            c.attrib.pop('t',None)
            return
        ET.SubElement(c,'{'+S+'}f').text=formula.lstrip('=')
        if n(v):
            c.attrib.pop('t',None); ET.SubElement(c,'{'+S+'}v').text=repr(v)
        else:
            c.set('t','str'); ET.SubElement(c,'{'+S+'}v').text=str(v)
    def formula(ref,label=False):
        x="'"+ref['source_sheet'].replace("'","''")+"'!"+ref['source_cell']
        if ref.get('transform'):
            if ref['transform']!='abs':raise ValueError('未知数值变换：'+str(ref['transform']))
            if label:raise ValueError('文字标签不能套用数值abs变换')
            x='ABS('+x+')'
        prefix=ref.get('strip_prefix') if label else None
        if prefix:x='SUBSTITUTE('+x+',"'+prefix.replace('"','""')+'","")'
        width=ref.get('wrap_width') if label else None
        if width:
            raw=str(value(ref['source_sheet'],ref['source_cell']) or '').replace('\n','')
            if prefix:raw=raw.replace(prefix,'')
            chunks=max(1,math.ceil(len(raw)/width)+3)
            x=f'LEFT({x},{width})'+''.join(f'&IF(LEN({x})>{i*width},CHAR(10)&MID({x},{i*width+1},{width}),"")' for i in range(1,chunks))
        suffix=ref.get('suffix','') if label else ''
        return x+('&"'+suffix.replace('"','""')+'"' if suffix else '')
    def cache(ser,tag,values,strings=False):
        container=ser.find('c:'+tag,NS)
        if container is None:return
        old=next(iter(container),None)
        f=old.find('c:f',NS).text if old is not None and old.find('c:f',NS) is not None else None
        if f is None:return
        for child in list(container):container.remove(child)
        ref=ET.SubElement(container,'{'+C+'}'+('strRef' if strings else 'numRef'))
        ET.SubElement(ref,'{'+C+'}f').text=f
        cache=ET.SubElement(ref,'{'+C+'}'+('strCache' if strings else 'numCache'))
        if not strings: ET.SubElement(cache,'{'+C+'}formatCode').text='General'
        ET.SubElement(cache,'{'+C+'}ptCount').set('val',str(len(values)))
        for i,v in enumerate(values):
            if v is not None:
                pt=ET.SubElement(cache,'{'+C+'}pt');pt.set('idx',str(i)); ET.SubElement(pt,'{'+C+'}v').text=str(v)
    edits=[]; ranks=[]; axis_updates=[]; contexts=[]; axis_groups={};scatter_updates=[]
    # Check the whole plan before rewriting any helpers. Excel can shift source
    # references after an inserted row while chart->helper references stay intact.
    for ci,chart in enumerate(manifest['charts'],1):
        chartpart=chart.get('chart_part')
        if not chartpart: raise ValueError('图表清单缺少chart_part，不能按序号推测图表文件：'+str(chart.get('question',ci)))
        if chartpart not in parts: raise KeyError(chartpart)
        root=ET.fromstring(parts[chartpart]); native_series=root.findall('.//c:ser',NS)
        audits=chart['series']
        is_scatter=chart.get('kind')=='scatter'
        if (root.find('.//c:scatterChart',NS) is not None)!=is_scatter:
            raise ValueError('原生散点图与manifest.kind必须一致，不能退回cat/val')
        if is_scatter and chart.get('sort_mode') not in (None,'original'):
            raise ValueError('散点图按功能保留原点序，不允许分类降序')
        if len(native_series)!=len(audits):raise ValueError('图表清单与实际系列数不符：'+chartpart)
        for ser,audit in zip(native_series,audits):
            roles=(('yVal','links'),('xVal','category_links')) if is_scatter else (('val','links'),('cat','category_links'))
            if is_scatter and (not audit.get('links') or len(audit['links'])!=len(audit.get('category_links',[]))):
                raise ValueError('散点图X/Y必须逐点配对且非空')
            for role,key in roles:
                container=ser.find('c:'+role,NS)
                if is_scatter and (container is None or container.find('c:numRef',NS) is None):
                    raise ValueError('scatter '+role+'必须使用numRef，不能退回分类引用')
                ref=container.find('.//c:f',NS) if container is not None else None
                expected=(audit['helper_sheet'],[x['helper_cell'].replace('$','').upper() for x in audit.get(key,[])])
                if ref is None or reference_cells(ref.text)!=expected:
                    raise ValueError('图表清单与实际辅助引用不符：'+chartpart+' '+role)
                for link in audit.get(key,[]):
                    helper=maps[audit['helper_sheet']].get(link['helper_cell'])
                    f=helper.find('s:f',NS) if helper is not None else None
                    if f is not None:
                        actual=formula_sources(f.text)
                        wanted={(link['source_sheet'],link['source_cell'].replace('$','').upper())}
                        if actual!=wanted:
                            raise ValueError('源数据位置已变化，请重建清单后刷新：'+audit['helper_sheet']+'!'+link['helper_cell']+
                                             '；现有回链='+str(sorted(actual))+'；清单='+str(sorted(wanted)))
        values=[numeric_value(link['source_sheet'],link['source_cell']) for audit in audits for link in audit['links']]
        finite=[v for v in values if n(v)]
        if is_scatter:
            contract=scatter_contract(chart,root)
            for role,key in (('x','category_links'),('y','links')):
                limit=contract[role]['limits']
                for audit in audits:
                    for link in audit[key]:
                        v=numeric_link_value(link)
                        if not n(v) or v<limit[0]-1e-12 or v>limit[1]+1e-12:
                            raise ValueError('scatter '+role+'数值超出范围'+str(limit)+'，请核对源数据')
            contexts.append({'chart':chart,'part':chartpart,'root':root,'series':native_series,'scatter':contract})
            continue
        contract=axis_contract(chart,root)
        limits=contract['limits']
        if limits is not None and any(v<limits[0]-1e-12 or v>limits[1]+1e-12 for v in finite):
            raise ValueError('数值超出'+str(contract['domain'])+'语义边界'+str(limits)+'，请核对源数据：'+str(chart.get('question',chartpart)))
        context={'chart':chart,'part':chartpart,'root':root,'series':native_series,'contract':contract,'values':finite}
        contexts.append(context)
        registry=axis_groups.setdefault(contract['group'],[])
        if registry:
            previous=registry[0]['contract']
            if (previous['domain'],previous['limits'],previous['unit'])!=(contract['domain'],contract['limits'],contract['unit']):
                raise ValueError('共同刻度组混入不同单位或语义，请分别设置axis_group：'+contract['group'])
        registry.append(context)
    for group,entries in axis_groups.items():
        finite=[v for entry in entries for v in entry['values']]
        if not finite: continue
        lo,hi=min(finite),max(finite)
        bounds=[pair for entry in entries for pair in entry['contract']['bounds']]
        if not bounds: continue  # Pie and doughnut charts have no value axis.
        old_lows=[a for a,b in bounds if a is not None];old_highs=[b for a,b in bounds if b is not None]
        overflow=any((a is not None and lo<a-1e-12) or (b is not None and hi>b+1e-12) for a,b in bounds)
        if not overflow: continue
        contract=entries[0]['contract']
        if any(len(e['contract']['axes'])!=1 for e in entries):
            raise ValueError('新数值超过现有轴，但无法唯一核对数值轴；请按制作方案重制：'+group)
        if contract['percent_stacked']:
            raise ValueError('100%结构图的显示轴应固定为0—1，请按制作方案重制：'+group)
        limits=contract['limits']
        if limits is not None:
            new_lo=min(old_lows+[limits[0]]);new_hi=max(old_highs+[limits[1]])
            if lo>=0 and any(e['root'].find('.//c:barChart',NS) is not None for e in entries):
                new_lo=min(0,new_lo)  # A zero display baseline is not a valid score of zero.
        elif contract['domain']=='numeric':
            span=max(hi-lo,abs(lo),abs(hi),1);padding=span*.1
            new_lo=min(old_lows+[lo-padding if lo<0 else 0]);new_hi=max(old_highs+[hi+padding])
        else:
            raise ValueError('新数值超过固定轴且单位边界未明确，请补axis_domain/axis_limits或重制：'+group)
        for entry in entries:
            axis=entry['contract']['axes'][0]
            set_axis_bound(axis,'max',new_hi);set_axis_bound(axis,'min',new_lo)
            entry['chart']['axis_min']=new_lo;entry['chart']['axis_max']=new_hi
        axis_updates.append({'axis_group':group,'old_bounds':bounds,'new_bounds':[new_lo,new_hi],
                             'charts':[e['part'] for e in entries]})
    for context in contexts:
        chart=context['chart'];chartpart=context['part'];root=context['root'];native_series=context['series'];audits=chart['series']
        if 'scatter' in context:
            for role,key in (('x','category_links'),('y','links')):
                contract=context['scatter'][role];bounds=contract['bounds'];limits=contract['limits']
                values=[numeric_link_value(link) for audit in audits for link in audit[key]]
                if any(v<bounds[0]-1e-12 or v>bounds[1]+1e-12 for v in values):
                    set_axis_bound(contract['axis'],'min',limits[0]);set_axis_bound(contract['axis'],'max',limits[1])
                    old_major,new_major=set_scatter_major_unit(contract['axis'],limits)
                    chart['scatter_axes'][role]['min']=limits[0];chart['scatter_axes'][role]['max']=limits[1]
                    chart['scatter_axes'][role]['major_unit']=new_major
                    axis_updates.append({'axis_group':chart.get('axis_group',chart['question']),'scatter_axis':role,'old_bounds':bounds,'new_bounds':limits,'old_major_unit':old_major,'new_major_unit':new_major,'charts':[chartpart]})
            for ser,audit in zip(native_series,audits):
                xy={}
                for role,key in (('xVal','category_links'),('yVal','links')):
                    links=copy.deepcopy(audit[key]);values=[]
                    for link in links:
                        v=numeric_link_value(link);link['value']=v;values.append(v)
                        set_helper(audit['helper_sheet'],link['helper_cell'],formula(link),v)
                    cache(ser,role,values)
                    audit[key]=links;xy[role]=values
                previous=(audit.get('x_values'),audit.get('values'))
                audit['x_values']=xy['xVal'];audit['values']=xy['yVal']
                if previous!=(audit['x_values'],audit['values']):edits.append({'question':chart['question'],'sheet':chart['sheet'],'anchor':chart['anchor'],'series':audit['name'],'roles':['xVal','yVal']})
            scatter_updates.append({'question':chart['question'],'part':chartpart,'points':sum(len(a['links']) for a in audits),'x_limits':context['scatter']['x']['limits'],'y_limits':context['scatter']['y']['limits']})
            parts[chartpart]=ET.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True)
            continue
        order=None
        if chart.get('sort_mode')=='group_descending':
            if len(audits)!=1: raise ValueError('降序面板必须为单系列完整人群分布')
            links=audits[0]['links']
            vals=[numeric_value(x['source_sheet'],x['source_cell']) for x in links]
            order=sorted(range(len(links)),key=lambda i:(-(vals[i] if n(vals[i]) else -math.inf),links[i].get('original_index',i)))
            if order!=list(range(len(order))):ranks.append({'question':chart['question'],'sheet':chart['sheet'],'anchor':chart['anchor']})
        for si,audit in enumerate(audits):
            links=copy.deepcopy(audit['links']); cats=copy.deepcopy(audit.get('category_links',[]))
            if not cats: raise ValueError('manifest缺少分类回链，请使用新版制作器生成：'+chart['question'])
            oldhelpers=[x['helper_cell'] for x in links]; oldcathelpers=[x['helper_cell'] for x in cats]
            if order is not None: links=[links[i] for i in order];cats=[cats[i] for i in order]
            vals=[];labels=[];numeric_categories=[]
            was_numeric_category=native_series[si].find('c:cat/c:numRef',NS) is not None
            for i,link in enumerate(links):
                link['helper_cell']=oldhelpers[i];v=numeric_value(link['source_sheet'],link['source_cell']);link['value']=v;vals.append(v)
                set_helper(audit['helper_sheet'],link['helper_cell'],formula(link),v)
            for i,cat in enumerate(cats):
                cat['helper_cell']=oldcathelpers[i];raw=value(cat['source_sheet'],cat['source_cell']);lab=str(raw if raw is not None else '')
                if cat.get('strip_prefix'):lab=lab.replace(cat['strip_prefix'],'')
                width=cat.get('wrap_width')
                if width:lab='\n'.join(lab[i:i+width] for i in range(0,len(lab),width))
                lab+=cat.get('suffix','');cat['value']=lab;labels.append(lab)
                numeric=(n(raw) or was_numeric_category) and re.fullmatch(r'-?(?:0|[1-9]\d*)(?:\.\d+)?',lab) is not None
                numeric_categories.append(numeric)
                cached_label=float(lab) if numeric else lab
                set_helper(audit['helper_sheet'],cat['helper_cell'],formula(cat,True),cached_label)
            if vals!=audit.get('values') or labels!=[x.get('value') for x in audit.get('category_links',[])]:edits.append({'question':chart['question'],'sheet':chart['sheet'],'anchor':chart['anchor'],'series':audit['name']})
            audit.update({'links':links,'category_links':cats,'values':vals})
            numeric_labels=all(numeric_categories)
            cache(native_series[si],'val',vals);cache(native_series[si],'cat',[float(x) for x in labels] if numeric_labels else labels,not numeric_labels)
        if order is not None:chart['option_indices']=[x.get('original_index',i) for i,x in enumerate(audits[0]['links'])]
        chart['option_labels']=[x['value'] for x in audits[0].get('category_links',[])]
        parts[chartpart]=ET.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True)
    for name,root in roots.items():parts[sheets[name]]=ET.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True)
    calc=wb.find('s:calcPr',NS)
    if calc is None:calc=ET.SubElement(wb,'{'+S+'}calcPr')
    calc.set('fullCalcOnLoad','1');calc.set('forceFullCalc','1')
    parts['xl/workbook.xml']=ET.tostring(wb,encoding='UTF-8',xml_declaration=True,standalone=True)
    output_path.parent.mkdir(parents=True,exist_ok=True)
    output_manifest.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(output_path,'x',ZIP_DEFLATED) as z:
        for k,v in parts.items():z.writestr(k,v)
    manifest['workbook']=str(output_path)
    report={'input':str(input_path),'output':str(output_path),'changed_series':edits,'reranked_panels':ranks,'axis_updates':axis_updates,'scatter_updates':scatter_updates,'counts_base_recomputed':False,'formula_source_cache_only':True,'formula_note':'源单元格若为公式，仅读取工作簿已有缓存；本工具不计算Excel公式，改公式后须先在Excel中重算并保存。','source_input_sha256':hashlib.sha256(input_path.read_bytes()).hexdigest()}
    manifest['refresh']=report
    with output_manifest.open('x',encoding='utf-8') as stream: stream.write(json.dumps(manifest,ensure_ascii=False,indent=2))
    return report
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input',required=True,type=Path);p.add_argument('--output',required=True,type=Path);p.add_argument('--manifest',required=True,type=Path);p.add_argument('--output-manifest',type=Path);a=p.parse_args()
    print(json.dumps(refresh(a.input,a.output,a.manifest,a.output_manifest),ensure_ascii=False))
